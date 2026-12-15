"""Add owner_hash to analysis_records for per-browser history

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-15

Existing rows keep owner_hash NULL: they belong to no browser and are no longer listed.
"""

import sqlalchemy as sa
from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("analysis_records", sa.Column("owner_hash", sa.String(64), nullable=True))
    op.create_index("ix_analysis_records_owner_hash", "analysis_records", ["owner_hash"])


def downgrade() -> None:
    op.drop_index("ix_analysis_records_owner_hash", table_name="analysis_records")
    with op.batch_alter_table("analysis_records") as batch:
        batch.drop_column("owner_hash")
