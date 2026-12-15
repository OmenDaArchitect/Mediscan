"""MEDISCAN LAB routes: six calculators plus the unit catalogue. Every result is saved to history."""

from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.browser_identity import BrowserOwner
from app.db.session import get_db
from app.schemas.common import ResultEnvelope
from app.schemas.laboratory import (
    BeerLambertRequest,
    ConcentrationConversionRequest,
    DilutionRequest,
    ReplicateStatisticsRequest,
    SolutionPreparationRequest,
    UnitConversionRequest,
)
from app.services import history_service
from app.services.laboratory import units
from app.services.laboratory.beer_lambert import beer_lambert
from app.services.laboratory.concentration import convert_concentration
from app.services.laboratory.dilution import dilution
from app.services.laboratory.replicate_stats import replicate_statistics
from app.services.laboratory.solution_preparation import solution_preparation
from app.services.laboratory.unit_conversion import convert_units

router = APIRouter(prefix="/api/laboratory", tags=["laboratory"])
DbSession = Annotated[Session, Depends(get_db)]


def _save(db: Session, owner: str, result: ResultEnvelope, request: BaseModel) -> ResultEnvelope:
    # Only successful calculations reach this point; invalid input raises InputValidationError (HTTP 400).
    return history_service.save_analysis(db, result, input_summary=request.model_dump(), owner=owner)


@router.get("/units", summary="Units available in each category")
def list_units() -> dict:
    return units.catalogue()


@router.post("/solution-preparation", response_model=ResultEnvelope, summary="Mass of solute for a target molarity")
def post_solution_preparation(request: SolutionPreparationRequest, db: DbSession, owner: BrowserOwner) -> ResultEnvelope:
    return _save(db, owner, solution_preparation(**request.model_dump()), request)


@router.post("/dilution", response_model=ResultEnvelope, summary="C₁V₁ = C₂V₂, solve for one unknown")
def post_dilution(request: DilutionRequest, db: DbSession, owner: BrowserOwner) -> ResultEnvelope:
    return _save(db, owner, dilution(**request.model_dump()), request)


@router.post("/concentration-conversion", response_model=ResultEnvelope, summary="Convert between concentration quantities")
def post_concentration_conversion(request: ConcentrationConversionRequest, db: DbSession, owner: BrowserOwner) -> ResultEnvelope:
    return _save(db, owner, convert_concentration(**request.model_dump()), request)


@router.post("/beer-lambert", response_model=ResultEnvelope, summary="A = ε·l·c, solve for one unknown")
def post_beer_lambert(request: BeerLambertRequest, db: DbSession, owner: BrowserOwner) -> ResultEnvelope:
    return _save(db, owner, beer_lambert(**request.model_dump()), request)


@router.post("/replicate-statistics", response_model=ResultEnvelope, summary="Mean, sample SD and %RSD")
def post_replicate_statistics(request: ReplicateStatisticsRequest, db: DbSession, owner: BrowserOwner) -> ResultEnvelope:
    return _save(db, owner, replicate_statistics(**request.model_dump()), request)


@router.post("/unit-conversion", response_model=ResultEnvelope, summary="Convert a value between units")
def post_unit_conversion(request: UnitConversionRequest, db: DbSession, owner: BrowserOwner) -> ResultEnvelope:
    return _save(db, owner, convert_units(**request.model_dump()), request)
