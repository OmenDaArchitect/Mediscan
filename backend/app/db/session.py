"""Database connection and migrations.

Beginner note: `init_database()` runs once when the app starts. It creates the SQLite
file if needed and applies any pending Alembic migrations, so you never have to run
migration commands by hand. Each request gets its own short-lived Session via `get_db`.
"""

from collections.abc import Iterator
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import Engine, create_engine, event
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session, sessionmaker

BACKEND_DIR = Path(__file__).resolve().parents[2]

_engine: Engine | None = None
_SessionLocal: sessionmaker[Session] | None = None


def resolve_database_url(url: str) -> str:
    """Make relative SQLite paths relative to backend/, whatever folder the server starts in."""
    parsed = make_url(url)
    if parsed.drivername.startswith("sqlite") and parsed.database not in (None, "", ":memory:"):
        path = Path(parsed.database)
        if not path.is_absolute():
            path = (BACKEND_DIR / path).resolve()
            parsed = parsed.set(database=str(path))
    return parsed.render_as_string(hide_password=False)


def _configparser_escape(value: str) -> str:
    """Escape `%` for Alembic's ConfigParser, which treats `%` as interpolation syntax.

    SQLAlchemy URL-encodes some path characters (e.g. a Windows path `C:\\My Folder` becomes
    `C%3A%5CMy Folder`). Doubling every `%` stores the text literally; Alembic's
    `get_main_option` turns `%%` back into `%`, so env.py receives the original URL.
    """
    return value.replace("%", "%%")


def _alembic_config(url: str) -> Config:
    config = Config(str(BACKEND_DIR / "alembic.ini"))
    config.set_main_option("script_location", _configparser_escape(str(BACKEND_DIR / "alembic")))
    config.set_main_option("sqlalchemy.url", _configparser_escape(url))
    return config


def init_database(url: str) -> Engine:
    global _engine, _SessionLocal
    resolved = resolve_database_url(url)
    engine = create_engine(resolved, connect_args={"check_same_thread": False})

    @event.listens_for(engine, "connect")
    def _sqlite_pragmas(dbapi_connection, _record) -> None:  # pragma: no cover - trivial
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    command.upgrade(_alembic_config(resolved), "head")
    _engine = engine
    _SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)
    return engine


def get_db() -> Iterator[Session]:
    """FastAPI dependency: one database session per request, always closed afterwards."""
    if _SessionLocal is None:
        raise RuntimeError("Database not initialised; call init_database() first.")
    session = _SessionLocal()
    try:
        yield session
    finally:
        session.close()
