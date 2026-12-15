"""Configuration checks that run before the server starts.

A misconfigured production server (for example a database on a temporary disk) should
refuse to start with a clear message instead of silently losing data later.
"""

import logging
import os
from pathlib import Path

from sqlalchemy.engine import make_url

from app.core.config import Settings
from app.db.session import resolve_database_url

VALID_LOG_LEVELS = {"CRITICAL", "ERROR", "WARNING", "INFO", "DEBUG"}


class ConfigurationError(RuntimeError):
    """Raised at start-up when settings are unusable."""


def _database_problems(settings: Settings) -> list[str]:
    try:
        url = make_url(settings.database_url)
    except Exception:  # noqa: BLE001 - any parse failure is a configuration problem
        return ["MEDISCAN_DATABASE_URL is not a valid database URL."]
    if not url.drivername.startswith("sqlite"):
        return ["MEDISCAN_DATABASE_URL must be a SQLite URL (sqlite:///...)."]
    if not settings.is_production:
        return []
    database = url.database or ""
    if database in ("", ":memory:"):
        return ["In production MEDISCAN_DATABASE_URL must point to a SQLite file, not memory."]
    path = Path(database)
    if not path.is_absolute():
        return [
            "In production MEDISCAN_DATABASE_URL must use an absolute path on persistent storage, "
            "e.g. sqlite:////data/mediscan.db (four slashes)."
        ]
    folder = Path(make_url(resolve_database_url(settings.database_url)).database or "").parent
    if not folder.is_dir():
        return [f"The database folder {folder} does not exist. Mount the persistent disk there."]
    if not os.access(folder, os.W_OK):
        return [f"The database folder {folder} is not writable by the server process."]
    return []


def _frontend_problems(settings: Settings) -> list[str]:
    if settings.frontend_dist is None:
        return ["In production MEDISCAN_FRONTEND_DIST must point to the built frontend."] if settings.is_production else []
    index = Path(settings.frontend_dist) / "index.html"
    if not index.is_file():
        return [f"MEDISCAN_FRONTEND_DIST has no index.html ({index}). Run `npm run build` in frontend/."]
    return []


def find_problems(settings: Settings) -> list[str]:
    problems = _database_problems(settings) + _frontend_problems(settings)
    if settings.log_level.upper() not in VALID_LOG_LEVELS:
        problems.append(f"MEDISCAN_LOG_LEVEL must be one of {', '.join(sorted(VALID_LOG_LEVELS))}.")
    for name in ("max_upload_mb", "max_image_megapixels", "health_rate_limit_per_minute", "health_max_concurrent"):
        if getattr(settings, name) < 1:
            problems.append(f"MEDISCAN_{name.upper()} must be at least 1.")
    return problems


def validate_settings(settings: Settings) -> None:
    """Raise ConfigurationError listing every problem, so all can be fixed in one go."""
    problems = find_problems(settings)
    if problems:
        message = "MEDISCAN cannot start:\n  - " + "\n  - ".join(problems)
        logging.getLogger("mediscan.startup").error(message)
        raise ConfigurationError(message)
