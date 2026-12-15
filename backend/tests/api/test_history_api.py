import uuid

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.schemas.common import Metric, ResultEnvelope
from app.services import history_service


def _save(db: Session, owner: str, module: str = "chemistry", title: str = "Aspirin") -> ResultEnvelope:
    envelope = ResultEnvelope(
        module=module,  # type: ignore[arg-type]
        created_at=history_service.utc_now_iso(),
        title=title,
        summary="Summary",
        metrics=[Metric(key="mw", label="Molecular weight", value=180.16, unit="g/mol")],
    )
    return history_service.save_analysis(db, envelope, {"smiles": "CC(=O)Oc1ccccc1C(=O)O"}, owner=owner)


def test_empty_history(client: TestClient, db: Session, owner: str) -> None:
    assert client.get("/api/history").json() == {"items": [], "total": 0}


def test_saved_analysis_is_listed_and_retrievable(client: TestClient, db: Session, owner: str) -> None:
    saved = _save(db, owner)
    assert saved.analysis_id
    listing = client.get("/api/history").json()
    assert listing["total"] == 1
    assert listing["items"][0]["id"] == saved.analysis_id
    assert listing["items"][0]["input_summary"] == {"smiles": "CC(=O)Oc1ccccc1C(=O)O"}
    result = client.get(f"/api/history/{saved.analysis_id}").json()
    assert result["metrics"][0]["value"] == 180.16
    assert result["analysis_id"] == saved.analysis_id


def test_history_filter_by_module_and_limit(client: TestClient, db: Session, owner: str) -> None:
    _save(db, owner, "chemistry"), _save(db, owner, "chemistry"), _save(db, owner, "laboratory")
    assert client.get("/api/history?module=chemistry").json()["total"] == 2
    assert len(client.get("/api/history?limit=1").json()["items"]) == 1
    assert client.get("/api/history?module=astrology").status_code == 422
    assert client.get("/api/history?limit=0").status_code == 422


def test_json_report_download(client: TestClient, db: Session, owner: str) -> None:
    saved = _save(db, owner)
    response = client.get(f"/api/history/{saved.analysis_id}/report.json")
    assert response.status_code == 200
    assert 'attachment; filename="mediscan-chemistry-aspirin-' in response.headers["content-disposition"]
    assert response.json()["result"]["title"] == "Aspirin"


def test_delete_one(client: TestClient, db: Session, owner: str) -> None:
    saved = _save(db, owner)
    assert client.delete(f"/api/history/{saved.analysis_id}").json() == {"status": "deleted", "deleted": 1}
    missing = client.get(f"/api/history/{saved.analysis_id}")
    assert missing.status_code == 404
    assert missing.json()["error"]["code"] == "NOT_FOUND"
    assert client.delete(f"/api/history/{saved.analysis_id}").status_code == 404


def test_clear_history_by_module(client: TestClient, db: Session, owner: str) -> None:
    _save(db, owner, "chemistry"), _save(db, owner, "laboratory")
    assert client.delete("/api/history?module=chemistry").json()["deleted"] == 1
    assert client.get("/api/history").json()["total"] == 1
    assert client.delete("/api/history").json()["deleted"] == 1


def test_invalid_and_unknown_ids(client: TestClient, db: Session, owner: str) -> None:
    bad = client.get("/api/history/not-a-uuid")
    assert bad.status_code == 422
    assert bad.json()["error"]["code"] == "VALIDATION_ERROR"
    assert client.get(f"/api/history/{uuid.uuid4()}").status_code == 404
