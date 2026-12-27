"""Add retryable transactional outbox delivery state.

Revision ID: 0002_outbox_delivery
Revises: 0001_initial_schema
"""
from alembic import op
import sqlalchemy as sa

revision = "0002_outbox_delivery"
down_revision = "0001_initial_schema"
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.add_column("outbox_events", sa.Column("status", sa.String(24), nullable=False, server_default="pending"))
    op.add_column("outbox_events", sa.Column("attempts", sa.Integer(), nullable=False, server_default="0"))
    op.add_column("outbox_events", sa.Column("available_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("outbox_events", sa.Column("last_error", sa.Text(), nullable=True))
    op.add_column("outbox_events", sa.Column("dead_lettered_at", sa.DateTime(timezone=True), nullable=True))
    op.execute("UPDATE outbox_events SET available_at = created_at WHERE available_at IS NULL")
    op.alter_column("outbox_events", "available_at", nullable=False)
    op.create_index("ix_outbox_events_status", "outbox_events", ["status"])
    op.create_index("ix_outbox_events_available_at", "outbox_events", ["available_at"])

def downgrade() -> None:
    op.drop_index("ix_outbox_events_available_at", table_name="outbox_events")
    op.drop_index("ix_outbox_events_status", table_name="outbox_events")
    op.drop_column("outbox_events", "dead_lettered_at")
    op.drop_column("outbox_events", "last_error")
    op.drop_column("outbox_events", "available_at")
    op.drop_column("outbox_events", "attempts")
    op.drop_column("outbox_events", "status")
