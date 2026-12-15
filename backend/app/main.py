"""MEDISCAN API entry point.

Run from the `backend/` folder:  uvicorn app.main:app --reload --port 8000
Interactive API docs:            http://localhost:8000/docs
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import chemistry, engineering, health, history, laboratory, system
from app.core.config import APP_VERSION, get_settings
from app.core.errors import register_error_handlers
from app.core.logging import configure_logging
from app.db.session import init_database


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(settings.log_level)
    init_database(settings.database_url)  # creates/migrates the SQLite history database

    app = FastAPI(
        title="MEDISCAN API",
        version=APP_VERSION,
        description="Educational scientific analysis platform: Health, Chemistry, Laboratory, Engineering.",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_methods=["GET", "POST", "DELETE"],
        allow_headers=["Content-Type"],
    )
    register_error_handlers(app)
    app.include_router(system.router)
    app.include_router(history.router)
    app.include_router(chemistry.router)
    app.include_router(laboratory.router)
    app.include_router(engineering.router)
    app.include_router(health.router)
    return app


app = create_app()
