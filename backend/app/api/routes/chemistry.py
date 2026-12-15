"""MEDISCAN CHEM routes."""

from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.browser_identity import BrowserOwner
from app.db.session import get_db
from app.schemas.common import ResultEnvelope
from app.services import history_service
from app.services.chemistry.service import analyse_smiles

router = APIRouter(prefix="/api/chemistry", tags=["chemistry"])
DbSession = Annotated[Session, Depends(get_db)]


class ChemistryRequest(BaseModel):
    smiles: str = Field(description="SMILES string, e.g. CC(=O)Oc1ccccc1C(=O)O for aspirin", max_length=2000)
    name: str | None = Field(default=None, description="Optional label such as 'Aspirin'", max_length=200)


@router.post("/analyze", response_model=ResultEnvelope, summary="Validate SMILES and calculate descriptors")
def analyze(request: ChemistryRequest, db: DbSession, owner: BrowserOwner) -> ResultEnvelope:
    result = analyse_smiles(request.smiles, request.name)
    # Only successful analyses reach this line; invalid input raises InvalidSmilesError (HTTP 400).
    return history_service.save_analysis(
        db,
        result,
        input_summary={"smiles": result.details["input_smiles"], "name": request.name},
        owner=owner,
    )
