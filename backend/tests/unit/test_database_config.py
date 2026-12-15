"""Regression tests: database URLs whose paths contain spaces or URL-encoded characters.

On Windows, SQLAlchemy renders a path like `C:\\Users\\Example User\\...` as
`C%3A%5CUsers%5CExample User%5C...`. Alembic stores the URL in a ConfigParser, which
used to reject the `%` with "invalid interpolation syntax".
"""

from pathlib import Path

from alembic import command
from sqlalchemy import create_engine, inspect
from sqlalchemy.engine import make_url

from app.db.session import _alembic_config, resolve_database_url

# A made-up Windows location with spaces, a drive colon and backslashes.
WINDOWS_DB_PATH = r"C:\Users\Example User\My Projects 2026\Mediscan\backend\mediscan.db"


def _windows_url() -> str:
    url = make_url("sqlite:///").set(database=WINDOWS_DB_PATH).render_as_string(hide_password=False)
    assert "%3A" in url and "%5C" in url  # the encoded form that triggered the bug
    return url


def test_alembic_config_accepts_url_encoded_windows_path() -> None:
    url = _windows_url()
    config = _alembic_config(url)  # raised ValueError before the fix
    stored = config.get_main_option("sqlalchemy.url")
    assert stored == url
    assert make_url(stored).database == WINDOWS_DB_PATH


def test_alembic_config_round_trips_literal_percent_signs() -> None:
    url = "sqlite:////data/100%25 done/mediscan.db"
    assert _alembic_config(url).get_main_option("sqlalchemy.url") == url


def test_migrations_run_in_folder_with_spaces_and_percent(tmp_path: Path) -> None:
    # Real migration on this machine through a path that SQLAlchemy must URL-encode.
    folder = tmp_path / "Work and codes" / "50% done"
    folder.mkdir(parents=True)
    url = resolve_database_url(f"sqlite:///{folder / 'mediscan.db'}")
    assert "%" in url

    command.upgrade(_alembic_config(url), "head")

    engine = create_engine(url)
    try:
        assert "analysis_records" in inspect(engine).get_table_names()
    finally:
        engine.dispose()
    assert (folder / "mediscan.db").exists()
