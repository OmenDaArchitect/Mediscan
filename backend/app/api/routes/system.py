"""System routes: status check, readiness check and module catalogue."""

import platform
from datetime import datetime, timezone
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import APP_VERSION, get_settings
from app.db.session import get_db
from app.domain.exceptions import ServiceUnavailableError
from app.schemas.common import ModuleInfo, SystemStatus
from app.services.module_catalog import list_modules

router = APIRouter(prefix="/api/system", tags=["system"])


@router.get(
    "/status", response_model=SystemStatus, response_model_exclude_none=True, summary="Check that the API is running"
)
def get_status() -> SystemStatus:
    settings = get_settings()
    return SystemStatus(
        app="MEDISCAN API",
        version=APP_VERSION,
        environment=None if settings.is_production else settings.env,
        python_version=None if settings.is_production else platform.python_version(),
        server_time=datetime.now(timezone.utc).isoformat(timespec="seconds"),
    )


@router.get("/ready", summary="Readiness check for the hosting platform: the database answers")
def get_ready(db: Annotated[Session, Depends(get_db)]) -> dict:
    try:
        db.execute(text("SELECT 1 FROM analysis_records LIMIT 1"))
    except Exception as exc:  # noqa: BLE001 - any database failure means "not ready"
        raise ServiceUnavailableError("The database is not available.") from exc
    return {"status": "ok"}


@router.get("/modules", response_model=list[ModuleInfo], summary="List modules and feature status")
def get_modules() -> list[ModuleInfo]:
    return list_modules()
