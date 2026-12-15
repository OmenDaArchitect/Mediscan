"""Single origin: the API serves the built web app with a fallback for app routes."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.main import create_app

INDEX = "<!doctype html><title>MEDISCAN test build</title>"


@pytest.fixture
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    dist = tmp_path / "dist"
    (dist / "assets").mkdir(parents=True)
    (dist / "index.html").write_text(INDEX)
    (dist / "favicon.svg").write_text("<svg/>")
    (dist / "assets" / "index-abc123.js").write_text("console.log('app')")
    (tmp_path / "secret.txt").write_text("outside the build folder")
    monkeypatch.setenv("MEDISCAN_FRONTEND_DIST", str(dist))
    get_settings.cache_clear()
    try:
        yield TestClient(create_app())
    finally:
        get_settings.cache_clear()


@pytest.mark.parametrize(
    "path", ["/", "/modules/health", "/modules/chemistry", "/history", "/history/0b7c5a52-1f1e-4c7e-9a43-2d1c3f6a9e10", "/no/such/page"]
)
def test_app_routes_return_the_web_app(client: TestClient, path: str) -> None:
    response = client.get(path)
    assert response.status_code == 200
    assert response.text == INDEX
    assert response.headers["content-type"].startswith("text/html")
    assert response.headers["cache-control"] == "no-cache"


def test_hashed_assets_are_served_with_long_caching(client: TestClient) -> None:
    response = client.get("/assets/index-abc123.js")
    assert response.status_code == 200
    assert "immutable" in response.headers["cache-control"]
    assert client.get("/assets/missing.js").status_code == 404


def test_top_level_files_are_served(client: TestClient) -> None:
    response = client.get("/favicon.svg")
    assert response.status_code == 200 and response.text == "<svg/>"


def test_api_routes_still_work_and_unknown_api_paths_stay_json(client: TestClient) -> None:
    assert client.get("/api/system/status").json()["status"] == "ok"
    for path in ("/api/does-not-exist", "/api", "/api/history/0b7c5a52-1f1e-4c7e-9a43-2d1c3f6a9e10"):
        response = client.get(path)
        assert response.status_code == 404, path
        assert response.json()["error"]["code"] == "NOT_FOUND"


@pytest.mark.parametrize("path", ["/../secret.txt", "/%2e%2e/secret.txt", "/assets/../../secret.txt", "/assets/%2e%2e/%2e%2e/secret.txt"])
def test_files_outside_the_build_folder_are_never_served(client: TestClient, path: str) -> None:
    response = client.get(path)
    assert "outside the build folder" not in response.text


def test_without_a_build_folder_nothing_is_served(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("MEDISCAN_FRONTEND_DIST", raising=False)
    get_settings.cache_clear()
    try:
        response = TestClient(create_app()).get("/modules/health")
    finally:
        get_settings.cache_clear()
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"
