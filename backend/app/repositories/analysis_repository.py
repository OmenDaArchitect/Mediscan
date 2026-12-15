"""All database reads and writes for analysis history live here (no SQL in routes)."""

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.models.analysis_record import AnalysisRecord


def add(session: Session, record: AnalysisRecord) -> AnalysisRecord:
    session.add(record)
    session.commit()
    return record


def get(session: Session, record_id: str) -> AnalysisRecord | None:
    return session.get(AnalysisRecord, record_id)


def list_recent(
    session: Session, *, module: str | None, limit: int, offset: int
) -> tuple[list[AnalysisRecord], int]:
    query = select(AnalysisRecord)
    count_query = select(func.count()).select_from(AnalysisRecord)
    if module:
        query = query.where(AnalysisRecord.module == module)
        count_query = count_query.where(AnalysisRecord.module == module)
    query = query.order_by(AnalysisRecord.created_at.desc()).limit(limit).offset(offset)
    return list(session.scalars(query)), session.scalar(count_query) or 0


def delete_one(session: Session, record_id: str) -> int:
    result = session.execute(delete(AnalysisRecord).where(AnalysisRecord.id == record_id))
    session.commit()
    return result.rowcount or 0


def delete_all(session: Session, *, module: str | None) -> int:
    statement = delete(AnalysisRecord)
    if module:
        statement = statement.where(AnalysisRecord.module == module)
    result = session.execute(statement)
    session.commit()
    return result.rowcount or 0
