"""Start-up configuration checks, especially the production rules."""

from pathlib import Path

import pytest

from app.core.config import Settings
from app.core.startup_checks import ConfigurationError, find_problems, validate_settings


def _dist(tmp_path: Path) -> Path:
    dist = tmp_path / "dist"
    dist.mkdir(exist_ok=True)
    (dist / "index.html").write_text("<!doctype html>")
    return dist


def _production(tmp_path: Path, **overrides: object) -> Settings:
    values: dict[str, object] = {
        "env": "production",
        "database_url": f"sqlite:///{tmp_path / 'mediscan.db'}",
        "frontend_dist": str(_dist(tmp_path)),
    }
    values.update(overrides)
    return Settings(_env_file=None, **values)  # type: ignore[arg-type]


def test_valid_production_settings_pass(tmp_path: Path) -> None:
    settings = _production(tmp_path)
    assert find_problems(settings) == []
    assert settings.secure_cookies and not settings.docs_enabled


def test_development_defaults_pass() -> None:
    settings = Settings(_env_file=None)
    assert find_problems(settings) == []
    assert settings.docs_enabled and not settings.secure_cookies


@pytest.mark.parametrize(
    ("database_url", "expected"),
    [
        ("sqlite:///./mediscan.db", "absolute path"),
        ("sqlite://", "not memory"),
        ("sqlite:///:memory:", "not memory"),
        ("postgresql://db/mediscan", "must be a SQLite URL"),
        ("sqlite:////no-such-mount/mediscan.db", "does not exist"),
    ],
)
def test_production_database_must_be_an_absolute_file_on_a_mounted_disk(
    tmp_path: Path, database_url: str, expected: str
) -> None:
    problems = find_problems(_production(tmp_path, database_url=database_url))
    assert any(expected in problem for problem in problems), problems


def test_production_requires_the_built_frontend(tmp_path: Path) -> None:
    assert any("MEDISCAN_FRONTEND_DIST" in p for p in find_problems(_production(tmp_path, frontend_dist=None)))
    empty = tmp_path / "empty"
    empty.mkdir()
    assert any("index.html" in p for p in find_problems(_production(tmp_path, frontend_dist=str(empty))))


def test_all_problems_are_reported_together(tmp_path: Path) -> None:
    settings = _production(
        tmp_path, database_url="sqlite:///rel.db", frontend_dist=None, log_level="LOUD", health_max_concurrent=0
    )
    with pytest.raises(ConfigurationError) as info:
        validate_settings(settings)
    message = str(info.value)
    for fragment in ("absolute path", "MEDISCAN_FRONTEND_DIST", "MEDISCAN_LOG_LEVEL", "MEDISCAN_HEALTH_MAX_CONCURRENT"):
        assert fragment in message


def test_docs_and_cookie_flags_can_be_overridden(tmp_path: Path) -> None:
    settings = _production(tmp_path, api_docs=True, cookie_secure=False)
    assert settings.docs_enabled and not settings.secure_cookies
