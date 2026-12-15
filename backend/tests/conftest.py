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
# The suite uploads many test images quickly; the limiter has its own tests (test_rate_limit.py).
os.environ["MEDISCAN_HEALTH_RATE_LIMIT_PER_MINUTE"] = "100000"

from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import delete  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from app.core.browser_identity import COOKIE_NAME, new_token, owner_hash  # noqa: E402
from app.db import session as db_session  # noqa: E402
from app.main import app  # noqa: E402
from app.models.analysis_record import AnalysisRecord  # noqa: E402

# The default test client acts as one browser with this identifier cookie.
TEST_BROWSER_TOKEN = new_token()


@pytest.fixture
def client() -> TestClient:
    return TestClient(app, cookies={COOKIE_NAME: TEST_BROWSER_TOKEN})


@pytest.fixture
def owner() -> str:
    """The owner hash of the default test client's browser."""
    return owner_hash(TEST_BROWSER_TOKEN)


@pytest.fixture
def db() -> Iterator[Session]:
    assert db_session._SessionLocal is not None
    session = db_session._SessionLocal()
    session.execute(delete(AnalysisRecord))  # each test starts with an empty history (all browsers)
    session.commit()
    try:
        yield session
    finally:
        session.close()
