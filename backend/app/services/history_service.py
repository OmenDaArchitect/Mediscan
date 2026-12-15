"""Analysis history: save results, list them, fetch one, delete."""

import uuid
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.config import APP_VERSION
from app.domain.exceptions import NotFoundError
from app.models.analysis_record import AnalysisRecord
from app.repositories import analysis_repository
from app.schemas.common import HistoryItem, HistoryList, ResultEnvelope


def save_analysis(session: Session, envelope: ResultEnvelope, input_summary: dict) -> ResultEnvelope:
    """Store a result and return it with its new `analysis_id`."""
    record_id = str(uuid.uuid4())
    saved = envelope.model_copy(update={"analysis_id": record_id})
    analysis_repository.add(
        session,
        AnalysisRecord(
            id=record_id,
            module=saved.module,
            title=saved.title[:200],
            summary=saved.summary,
            input_summary=input_summary,
            result=saved.model_dump(mode="json"),
            app_version=APP_VERSION,
            created_at=datetime.fromisoformat(saved.created_at),
        ),
    )
    return saved


def _to_item(record: AnalysisRecord) -> HistoryItem:
    created = record.created_at
    if created.tzinfo is None:  # SQLite returns naive datetimes; values are stored in UTC
        created = created.replace(tzinfo=timezone.utc)
    return HistoryItem(
        id=record.id,
        module=record.module,  # type: ignore[arg-type]
        title=record.title,
        summary=record.summary,
        input_summary=record.input_summary,
        created_at=created.isoformat(timespec="seconds"),
    )


def list_history(session: Session, *, module: str | None, limit: int, offset: int) -> HistoryList:
    records, total = analysis_repository.list_recent(session, module=module, limit=limit, offset=offset)
    return HistoryList(items=[_to_item(r) for r in records], total=total)


def get_result(session: Session, record_id: str) -> ResultEnvelope:
    record = analysis_repository.get(session, record_id)
    if record is None:
        raise NotFoundError("That analysis was not found. It may have been deleted.")
    return ResultEnvelope.model_validate(record.result)


def delete_analysis(session: Session, record_id: str) -> int:
    deleted = analysis_repository.delete_one(session, record_id)
    if deleted == 0:
        raise NotFoundError("That analysis was not found. It may already have been deleted.")
    return deleted


def clear_history(session: Session, *, module: str | None) -> int:
    return analysis_repository.delete_all(session, module=module)


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")
