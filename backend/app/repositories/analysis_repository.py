"""All database reads and writes for analysis history live here (no SQL in routes).

Every query is limited to one owner (one browser), so a browser can never read or
delete another browser's records.
"""

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.models.analysis_record import AnalysisRecord


def add(session: Session, record: AnalysisRecord) -> AnalysisRecord:
    session.add(record)
    session.commit()
    return record


def get(session: Session, record_id: str, *, owner: str) -> AnalysisRecord | None:
    query = select(AnalysisRecord).where(AnalysisRecord.id == record_id, AnalysisRecord.owner_hash == owner)
    return session.scalars(query).first()


def list_recent(
    session: Session, *, owner: str, module: str | None, limit: int, offset: int
) -> tuple[list[AnalysisRecord], int]:
    query = select(AnalysisRecord).where(AnalysisRecord.owner_hash == owner)
    count_query = select(func.count()).select_from(AnalysisRecord).where(AnalysisRecord.owner_hash == owner)
    if module:
        query = query.where(AnalysisRecord.module == module)
        count_query = count_query.where(AnalysisRecord.module == module)
    query = query.order_by(AnalysisRecord.created_at.desc()).limit(limit).offset(offset)
    return list(session.scalars(query)), session.scalar(count_query) or 0


def delete_one(session: Session, record_id: str, *, owner: str) -> int:
    statement = delete(AnalysisRecord).where(AnalysisRecord.id == record_id, AnalysisRecord.owner_hash == owner)
    result = session.execute(statement)
    session.commit()
    return result.rowcount or 0


def delete_all(session: Session, *, owner: str, module: str | None) -> int:
    statement = delete(AnalysisRecord).where(AnalysisRecord.owner_hash == owner)
    if module:
        statement = statement.where(AnalysisRecord.module == module)
    result = session.execute(statement)
    session.commit()
    return result.rowcount or 0
