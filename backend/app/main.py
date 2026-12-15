"""MEDISCAN API entry point.

Run from the `backend/` folder:  uvicorn app.main:app --reload --port 8000
Interactive API docs:            http://localhost:8000/docs (off in production unless MEDISCAN_API_DOCS=true)
Production start-up command:     see the README "Deployment" section (exactly one worker).
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import chemistry, engineering, health, history, laboratory, system
from app.core.config import APP_VERSION, get_settings
from app.core.errors import register_error_handlers
from app.core.frontend import mount_frontend
from app.core.logging import configure_logging
from app.core.rate_limit import UploadLimiter
from app.core.startup_checks import validate_settings
from app.db.session import init_database


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(settings.log_level)
    validate_settings(settings)  # stops start-up with a clear message if the configuration is unusable
    init_database(settings.database_url)  # creates/migrates the SQLite history database

    docs = settings.docs_enabled
    app = FastAPI(
        title="MEDISCAN API",
        version=APP_VERSION,
        description="Educational scientific analysis platform: Health, Chemistry, Laboratory, Engineering.",
        docs_url="/docs" if docs else None,
        redoc_url="/redoc" if docs else None,
        openapi_url="/openapi.json" if docs else None,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_methods=["GET", "POST", "DELETE"],
        allow_headers=["Content-Type"],
    )
    register_error_handlers(app)
    # One limiter per app (and so per server process): HEALTH uploads only.
    app.state.health_upload_limiter = UploadLimiter(
        settings.health_rate_limit_per_minute, settings.health_max_concurrent
    )
    app.include_router(system.router)
    app.include_router(history.router)
    app.include_router(chemistry.router)
    app.include_router(laboratory.router)
    app.include_router(engineering.router)
    app.include_router(health.router)
    if settings.frontend_dist:
        mount_frontend(app, settings.frontend_dist)  # single origin: the API also serves the web app
    return app


app = create_app()
