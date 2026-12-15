"""Analysis history routes: list, open, download report, delete."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.common import DeleteResult, HistoryList, ModuleId, ResultEnvelope
from app.services import history_service
from app.utils.reporting import build_json_report, report_filename

router = APIRouter(prefix="/api/history", tags=["history"])
DbSession = Annotated[Session, Depends(get_db)]


@router.get("", response_model=HistoryList, summary="List saved analyses, newest first")
def list_history(
    db: DbSession,
    module: ModuleId | None = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> HistoryList:
    return history_service.list_history(db, module=module, limit=limit, offset=offset)


@router.get("/{analysis_id}", response_model=ResultEnvelope, summary="Get one saved result")
def get_analysis(analysis_id: UUID, db: DbSession) -> ResultEnvelope:
    return history_service.get_result(db, str(analysis_id))


@router.get("/{analysis_id}/report.json", summary="Download a saved result as a JSON report")
def download_json_report(analysis_id: UUID, db: DbSession) -> JSONResponse:
    envelope = history_service.get_result(db, str(analysis_id))
    return JSONResponse(
        content=build_json_report(envelope),
        headers={"Content-Disposition": f'attachment; filename="{report_filename(envelope)}"'},
    )


@router.delete("/{analysis_id}", response_model=DeleteResult, summary="Delete one saved analysis")
def delete_analysis(analysis_id: UUID, db: DbSession) -> DeleteResult:
    return DeleteResult(deleted=history_service.delete_analysis(db, str(analysis_id)))


@router.delete("", response_model=DeleteResult, summary="Delete all saved analyses (optionally one module)")
def clear_history(db: DbSession, module: ModuleId | None = None) -> DeleteResult:
    return DeleteResult(deleted=history_service.clear_history(db, module=module))
