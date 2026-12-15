"""System routes: status check and module catalogue."""

import platform
from datetime import datetime, timezone

from fastapi import APIRouter

from app.core.config import APP_VERSION, get_settings
from app.schemas.common import ModuleInfo, SystemStatus
from app.services.module_catalog import list_modules

router = APIRouter(prefix="/api/system", tags=["system"])


@router.get("/status", response_model=SystemStatus, summary="Check that the API is running")
def get_status() -> SystemStatus:
    return SystemStatus(
        app="MEDISCAN API",
        version=APP_VERSION,
        environment=get_settings().env,
        python_version=platform.python_version(),
        server_time=datetime.now(timezone.utc).isoformat(timespec="seconds"),
    )


@router.get("/modules", response_model=list[ModuleInfo], summary="List modules and feature status")
def get_modules() -> list[ModuleInfo]:
    return list_modules()
