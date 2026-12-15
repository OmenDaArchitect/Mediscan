"""The app as it runs in production: docs hidden, status trimmed, readiness check."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings
from app.db.session import get_db
from app.main import app as development_app
from app.main import create_app


@pytest.fixture
def production_app(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[FastAPI]:
    dist = tmp_path / "dist"
    (dist / "assets").mkdir(parents=True)
    (dist / "index.html").write_text("<!doctype html><title>MEDISCAN</title>")
    monkeypatch.setenv("MEDISCAN_ENV", "production")
    monkeypatch.setenv("MEDISCAN_FRONTEND_DIST", str(dist))
    # MEDISCAN_DATABASE_URL already points to the absolute test database (tests/conftest.py).
    get_settings.cache_clear()
    try:
        yield create_app()
    finally:
        get_settings.cache_clear()


def test_docs_are_hidden_in_production(production_app: FastAPI) -> None:
    client = TestClient(production_app)
    for path in ("/docs", "/redoc", "/openapi.json"):
        response = client.get(path)
        assert "swagger" not in response.text.lower() and "openapi" not in response.text.lower(), path


def test_docs_stay_available_in_development() -> None:
    client = TestClient(development_app)
    assert client.get("/openapi.json").status_code == 200
    assert client.get("/docs").status_code == 200


def test_docs_can_be_re_enabled_in_production(production_app: FastAPI, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("MEDISCAN_API_DOCS", "true")
    get_settings.cache_clear()
    client = TestClient(create_app())
    assert client.get("/openapi.json").status_code == 200


def test_status_hides_environment_details_in_production(production_app: FastAPI) -> None:
    body = TestClient(production_app).get("/api/system/status").json()
    assert body["status"] == "ok" and body["app"] == "MEDISCAN API"
    assert "python_version" not in body and "environment" not in body


def test_history_cookie_is_secure_in_production(production_app: FastAPI) -> None:
    response = TestClient(production_app, base_url="https://testserver").get("/api/history")
    assert "Secure" in response.headers["set-cookie"]


def test_ready_reports_ok_when_the_database_answers() -> None:
    response = TestClient(development_app).get("/api/system/ready")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ready_reports_503_when_the_database_is_unusable() -> None:
    empty = sessionmaker(bind=create_engine("sqlite://"))  # no tables: like a wrong or empty disk

    def broken_db() -> Iterator[Session]:
        session = empty()
        try:
            yield session
        finally:
            session.close()

    development_app.dependency_overrides[get_db] = broken_db
    try:
        response = TestClient(development_app).get("/api/system/ready")
    finally:
        development_app.dependency_overrides.clear()
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "NOT_READY"
