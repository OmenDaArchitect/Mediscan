from datetime import datetime

from sqlalchemy import JSON, DateTime, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class AnalysisRecord(Base):
    """One saved analysis. Stores the input summary and the full result.

    Privacy rule (decision D4): never store uploaded images or file contents here,
    only small descriptive metadata.
    """

    __tablename__ = "analysis_records"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    module: Mapped[str] = mapped_column(String(20), index=True)
    title: Mapped[str] = mapped_column(String(200))
    summary: Mapped[str] = mapped_column(Text)
    input_summary: Mapped[dict] = mapped_column(JSON)
    result: Mapped[dict] = mapped_column(JSON)
    app_version: Mapped[str] = mapped_column(String(20))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    # SHA-256 of the browser identifier cookie (see core/browser_identity.py). Records saved
    # before per-browser history (migration 0002) have no owner and are not shown to anyone.
    owner_hash: Mapped[str | None] = mapped_column(String(64), index=True, nullable=True)
