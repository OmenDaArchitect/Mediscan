"""MEDISCAN ENGINEER routes: four calculators, a unit converter and the material browser.

Every successful calculation or comparison is saved to history.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.browser_identity import BrowserOwner
from app.db.session import get_db
from app.repositories.materials_repository import MaterialCatalogue, default_catalogue
from app.schemas.common import ResultEnvelope
from app.schemas.engineering import (
    EngineeringUnitConversionRequest,
    ForceMotionRequest,
    MaterialComparisonRequest,
    StressStrainRequest,
    ThermalExpansionRequest,
    WorkPowerTorqueRequest,
)
from app.services import history_service
from app.services.engineering import materials, units
from app.services.engineering.force_motion import force_motion
from app.services.engineering.stress_strain import stress_strain
from app.services.engineering.thermal_expansion import thermal_expansion
from app.services.engineering.unit_conversion import convert_engineering_units
from app.services.engineering.work_power_torque import work_power_torque

router = APIRouter(prefix="/api/engineering", tags=["engineering"])
DbSession = Annotated[Session, Depends(get_db)]


def get_material_catalogue() -> MaterialCatalogue:
    """Dependency so tests can supply their own catalogue."""
    return default_catalogue()


Catalogue = Annotated[MaterialCatalogue, Depends(get_material_catalogue)]


def _save(db: Session, owner: str, result: ResultEnvelope, request: BaseModel) -> ResultEnvelope:
    # Only successful calculations reach this point; invalid input raises InputValidationError (HTTP 400).
    return history_service.save_analysis(db, result, input_summary=request.model_dump(), owner=owner)


@router.get("/units", summary="Units available in each engineering category")
def list_units() -> dict:
    return units.catalogue()


@router.post("/unit-conversion", response_model=ResultEnvelope, summary="Convert a value between engineering units")
def post_unit_conversion(request: EngineeringUnitConversionRequest, db: DbSession, owner: BrowserOwner) -> ResultEnvelope:
    return _save(db, owner, convert_engineering_units(**request.model_dump()), request)


@router.post("/stress-strain", response_model=ResultEnvelope, summary="Normal stress, strain, Hooke's law, axial elongation")
def post_stress_strain(request: StressStrainRequest, db: DbSession, owner: BrowserOwner) -> ResultEnvelope:
    return _save(db, owner, stress_strain(**request.model_dump()), request)


@router.post("/force-motion", response_model=ResultEnvelope, summary="F = m·a, weight, constant-acceleration motion")
def post_force_motion(request: ForceMotionRequest, db: DbSession, owner: BrowserOwner) -> ResultEnvelope:
    return _save(db, owner, force_motion(**request.model_dump()), request)


@router.post("/work-power-torque", response_model=ResultEnvelope, summary="Work, energy, power and torque")
def post_work_power_torque(request: WorkPowerTorqueRequest, db: DbSession, owner: BrowserOwner) -> ResultEnvelope:
    return _save(db, owner, work_power_torque(**request.model_dump()), request)


@router.post("/thermal-expansion", response_model=ResultEnvelope, summary="Linear and volumetric thermal expansion")
def post_thermal_expansion(request: ThermalExpansionRequest, db: DbSession, owner: BrowserOwner) -> ResultEnvelope:
    return _save(db, owner, thermal_expansion(**request.model_dump()), request)


@router.get("/materials/status", summary="Whether verified material data is available, with property definitions and sources")
def get_materials_status(catalogue: Catalogue) -> dict:
    return materials.catalogue_status(catalogue)


@router.get("/materials", summary="List materials, optionally filtered by category or search text")
def get_materials(
    catalogue: Catalogue,
    category: Annotated[str | None, Query()] = None,
    search: Annotated[str | None, Query(max_length=100)] = None,
) -> list[dict]:
    return materials.list_materials(category=category, search=search, catalogue=catalogue)


@router.post("/materials/compare", response_model=ResultEnvelope, summary="Compare 2–6 materials side by side")
def post_compare_materials(
    request: MaterialComparisonRequest, db: DbSession, catalogue: Catalogue, owner: BrowserOwner
) -> ResultEnvelope:
    result = materials.compare_materials(request.material_ids, request.properties, catalogue=catalogue)
    return _save(db, owner, result, request)
