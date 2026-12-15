"""Shared test setup.

Tests use a throw-away SQLite file, set BEFORE the app is imported, so your real
mediscan.db is never touched.
"""

import os
import tempfile
from collections.abc import Iterator
from pathlib import Path

import pytest

_TEST_DB = Path(tempfile.mkdtemp(prefix="mediscan-test-")) / "test.db"
os.environ["MEDISCAN_DATABASE_URL"] = f"sqlite:///{_TEST_DB}"

from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from app.db import session as db_session  # noqa: E402
from app.main import app  # noqa: E402
from app.repositories import analysis_repository  # noqa: E402


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


@pytest.fixture
def db() -> Iterator[Session]:
    assert db_session._SessionLocal is not None
    session = db_session._SessionLocal()
    analysis_repository.delete_all(session, module=None)  # each test starts with empty history
    try:
        yield session
    finally:
        session.close()
