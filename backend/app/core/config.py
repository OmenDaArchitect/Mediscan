"""Application settings, read from environment variables (and an optional .env file).

Beginner note: settings live here so that nothing secret or machine-specific is
hard-coded in the source. Copy `.env.example` to `.env` to change them locally.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

APP_VERSION = "0.1.0"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="MEDISCAN_", env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    env: str = "development"
    log_level: str = "INFO"
    # Comma-separated list of browser origins allowed to call the API directly.
    # In development the Vite proxy is used, so CORS is only a fallback.
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    max_upload_mb: int = 10
    # HEALTH: largest image accepted, checked from the file header before any decoding.
    max_image_megapixels: int = 40
    # SQLite file for analysis history. Relative paths are resolved from the backend/ folder.
    database_url: str = "sqlite:///./mediscan.db"
    # Send the browser-history cookie only over HTTPS. Unset means: on in production, off otherwise.
    cookie_secure: bool | None = None
    # Folder of the built frontend (frontend/dist). When set, the API also serves the web app,
    # so one origin serves everything. Leave unset in development (Vite serves the frontend).
    frontend_dist: str | None = None
    # Interactive API docs (/docs, /redoc, /openapi.json). Unset means: off in production, on otherwise.
    api_docs: bool | None = None
    # HEALTH uploads: per-client-IP limit per minute, and how many analyses may run at once.
    health_rate_limit_per_minute: int = 20
    health_max_concurrent: int = 2

    @property
    def is_production(self) -> bool:
        return self.env.strip().lower() == "production"

    @property
    def docs_enabled(self) -> bool:
        return (not self.is_production) if self.api_docs is None else self.api_docs

    @property
    def secure_cookies(self) -> bool:
        return self.is_production if self.cookie_secure is None else self.cookie_secure

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    """Return one shared Settings object (created on first use)."""
    return Settings()
