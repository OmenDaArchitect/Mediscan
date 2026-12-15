"""Create analysis_records table

Revision ID: 0001
Revises:
Create Date: 2026-12-15
"""

import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "analysis_records",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("module", sa.String(20), nullable=False),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("input_summary", sa.JSON(), nullable=False),
        sa.Column("result", sa.JSON(), nullable=False),
        sa.Column("app_version", sa.String(20), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_analysis_records_module", "analysis_records", ["module"])
    op.create_index("ix_analysis_records_created_at", "analysis_records", ["created_at"])


def downgrade() -> None:
    op.drop_index("ix_analysis_records_created_at", table_name="analysis_records")
    op.drop_index("ix_analysis_records_module", table_name="analysis_records")
    op.drop_table("analysis_records")
