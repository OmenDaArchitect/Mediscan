"""Per-browser history: each browser only sees, reopens and deletes its own records."""

import sqlite3
from pathlib import Path

from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.browser_identity import COOKIE_NAME, new_token, owner_hash
from app.main import app

DILUTION = {"c1": 1, "v1": 10, "c2": 0.1, "v2": None}


def _browser(token: str | None = None) -> TestClient:
    return TestClient(app, cookies={COOKIE_NAME: token} if token else None)


def _analyse(browser: TestClient) -> str:
    response = browser.post("/api/laboratory/dilution", json=DILUTION)
    assert response.status_code == 200, response.text
    return response.json()["analysis_id"]


def test_new_browser_receives_a_random_httponly_cookie(db: Session) -> None:
    first, second = _browser(), _browser()
    first_response = first.get("/api/history")
    cookie_header = first_response.headers["set-cookie"]
    assert cookie_header.startswith(f"{COOKIE_NAME}=")
    assert "HttpOnly" in cookie_header and "SameSite=lax" in cookie_header and "Path=/api" in cookie_header
    second.get("/api/history")
    token_a, token_b = first.cookies[COOKIE_NAME], second.cookies[COOKIE_NAME]
    assert len(token_a) == 43 and token_a != token_b  # 256 random bits each
    # A browser that already has a valid cookie is not given a new one.
    assert "set-cookie" not in first.get("/api/history").headers


def test_two_browsers_cannot_see_or_delete_each_others_records(db: Session) -> None:
    alice, bob = _browser(new_token()), _browser(new_token())
    alice_id, bob_id = _analyse(alice), _analyse(bob)

    assert [item["id"] for item in alice.get("/api/history").json()["items"]] == [alice_id]
    assert [item["id"] for item in bob.get("/api/history").json()["items"]] == [bob_id]

    # Another browser's record looks exactly like a missing one.
    for path in (f"/api/history/{alice_id}", f"/api/history/{alice_id}/report.json"):
        response = bob.get(path)
        assert response.status_code == 404
        assert response.json()["error"]["code"] == "NOT_FOUND"
    assert bob.delete(f"/api/history/{alice_id}").status_code == 404

    # Delete-all only removes the caller's own records.
    assert bob.delete("/api/history").json()["deleted"] == 1
    assert alice.get("/api/history").json()["total"] == 1
    assert alice.get(f"/api/history/{alice_id}").status_code == 200


def test_invalid_cookie_is_replaced_and_sees_nothing(db: Session) -> None:
    alice = _browser(new_token())
    _analyse(alice)
    for forged in ("", "abc", "x" * 43 + "!", owner_hash("guess")):
        browser = _browser(forged or None)
        response = browser.get("/api/history")
        assert response.json()["total"] == 0
        replacement = response.cookies[COOKIE_NAME]
        assert len(replacement) == 43 and replacement != forged


def test_records_store_only_a_hash_of_the_cookie(db: Session) -> None:
    token = new_token()
    record_id = _analyse(_browser(token))
    row = db.execute(
        text("select owner_hash from analysis_records where id = :id"), {"id": record_id}
    ).one()
    assert row.owner_hash == owner_hash(token)
    assert token not in row.owner_hash


def test_records_without_an_owner_are_hidden(client: TestClient, db: Session) -> None:
    _analyse(client)
    db.execute(text("update analysis_records set owner_hash = NULL"))
    db.commit()
    assert client.get("/api/history").json()["total"] == 0


def test_migration_0002_upgrades_an_existing_database(tmp_path: Path) -> None:
    from alembic import command

    from app.db.session import _alembic_config, resolve_database_url

    url = resolve_database_url(f"sqlite:///{tmp_path / 'old.db'}")
    command.upgrade(_alembic_config(url), "0001")
    connection = sqlite3.connect(tmp_path / "old.db")
    connection.execute(
        "insert into analysis_records values ('11111111-1111-1111-1111-111111111111', 'chemistry', 'Old', 's',"
        " '{}', '{}', '0.1.0', '2026-01-01 00:00:00')"
    )
    connection.commit()
    command.upgrade(_alembic_config(url), "head")  # what the server runs at start-up
    columns = [row[1] for row in connection.execute("pragma table_info(analysis_records)")]
    assert "owner_hash" in columns
    assert connection.execute("select owner_hash from analysis_records").fetchone() == (None,)
    assert connection.execute("select version_num from alembic_version").fetchone() == ("0002",)
    connection.close()
