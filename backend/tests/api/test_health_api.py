import builtins
import json
import tempfile

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.analysis_record import AnalysisRecord
from tests import health_images as hi

URL = "/api/health/image-quality"
PNG = {"Content-Type": "image/png"}


def post(client: TestClient, data: bytes, content_type: str = "image/png", **headers):
    return client.post(URL, content=data, headers={"Content-Type": content_type, **headers})


def test_limits(client: TestClient) -> None:
    body = client.get("/api/health/limits").json()
    assert body["formats"] == ["JPEG", "PNG"]
    assert body["max_bytes"] == 10 * 1024 * 1024 and body["max_megapixels"] == 40 and body["min_side_px"] == 32


def test_analysis_is_saved_without_file_name_or_image(client: TestClient, db: Session) -> None:
    response = post(client, hi.encode(hi.two_level(0, 255)),
                    **{"Content-Disposition": 'attachment; filename="patient-jane-doe-scan.png"'})
    assert response.status_code == 200, response.json()
    result = response.json()
    assert result["module"] == "health"
    assert result["title"] == "Image quality — 100 × 100 PNG"
    assert {m["key"]: m["value"] for m in result["metrics"]}["sharpness"] == pytest.approx(255**2 * 2 / 98, rel=1e-5)
    assert result["details"]["image_stored"] is False

    record = db.scalars(select(AnalysisRecord)).one()
    assert record.module == "health"
    assert set(record.input_summary) == {"format", "file_size_bytes", "width", "height"}
    stored = json.dumps(record.input_summary) + json.dumps(record.result) + record.title + record.summary
    assert "jane" not in stored.lower() and "filename" not in stored.lower()
    assert len(stored) < 20_000  # results and metadata only, no pixel data

    listing = client.get("/api/history?module=health").json()
    assert listing["total"] == 1 and "jane" not in json.dumps(listing).lower()
    report = client.get(f"/api/history/{result['analysis_id']}/report.json")
    assert report.status_code == 200
    assert report.json()["result"]["details"]["histogram"] == result["details"]["histogram"]


def test_jpeg_with_exif_gps_stores_no_metadata(client: TestClient, db: Session) -> None:
    response = post(client, hi.jpeg_with_exif_gps(), "image/jpeg")
    assert response.status_code == 200
    stored = json.dumps(db.scalars(select(AnalysisRecord)).one().result)
    assert "SECRET-CAMERA-MODEL" not in stored and "GPS" not in stored


def test_nothing_is_written_to_disk_during_analysis(client: TestClient, db: Session, monkeypatch) -> None:
    """Python-level file writes and temporary files are forbidden while the request runs."""
    real_open = builtins.open

    def guarded_open(file, mode="r", *args, **kwargs):
        if any(flag in mode for flag in "wax+"):
            raise AssertionError(f"file write attempted: {file}")
        return real_open(file, mode, *args, **kwargs)

    def forbidden(*args, **kwargs):
        raise AssertionError("temporary file created")

    monkeypatch.setattr(builtins, "open", guarded_open)
    for name in ("TemporaryFile", "NamedTemporaryFile", "SpooledTemporaryFile", "mkstemp", "mkdtemp"):
        monkeypatch.setattr(tempfile, name, forbidden)
    response = post(client, hi.encode(hi.checkerboard(size=(3000, 2000), square=40).convert("RGB"), "JPEG"), "image/jpeg")
    assert response.status_code == 200, response.json()


@pytest.mark.parametrize("data, content_type, status, code, message", [
    (b"plain text, not an image", "image/png", 415, "UNSUPPORTED_MEDIA_TYPE", "not a recognised image"),
    (hi.encode(hi.gradient(), "GIF"), "image/gif", 415, "UNSUPPORTED_MEDIA_TYPE", "GIF"),
    (hi.truncated(hi.encode(hi.checkerboard())), "image/png", 400, "INVALID_INPUT", "damaged or incomplete"),
    (hi.huge_declared_png(), "image/png", 400, "INVALID_INPUT", "limit is 40 megapixels"),
    (hi.encode(hi.uniform(size=(20, 20))), "image/png", 400, "INVALID_INPUT", "at least 32 pixels"),
    (hi.encode(hi.uniform(90)), "image/png", 400, "INVALID_INPUT", "blank"),
    (hi.animated_png(), "image/png", 400, "INVALID_INPUT", "multi-frame"),
    (b"", "image/png", 400, "INVALID_INPUT", "No file was received"),
])
def test_invalid_uploads_are_rejected_and_not_saved(client: TestClient, db: Session, data, content_type, status, code, message) -> None:
    response = post(client, data, content_type)
    assert response.status_code == status
    error = response.json()["error"]
    assert error["code"] == code and message in error["message"] and error["field"] == "file"
    assert client.get("/api/history").json()["total"] == 0


def test_file_over_10_mb_is_rejected_with_413(client: TestClient, db: Session) -> None:
    data = hi.encode(hi.checkerboard()) + b"\x00" * (10 * 1024 * 1024)
    response = post(client, data)
    assert response.status_code == 413
    assert response.json()["error"]["code"] == "PAYLOAD_TOO_LARGE"
    assert client.get("/api/history").json()["total"] == 0


def test_health_route_does_not_clash_with_system_status(client: TestClient) -> None:
    assert client.get("/api/system/status").status_code == 200
