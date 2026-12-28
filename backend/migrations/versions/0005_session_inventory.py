"""Add session inventory timestamps.

Revision ID: 0005_session_inventory
Revises: 0004_auth_rate_limits
"""
from alembic import op
import sqlalchemy as sa

revision = "0005_session_inventory"
down_revision = "0004_auth_rate_limits"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "sessions",
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.add_column(
        "sessions",
        sa.Column("last_seen_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_sessions_created_at", "sessions", ["created_at"])
    op.create_index("ix_sessions_last_seen_at", "sessions", ["last_seen_at"])


def downgrade() -> None:
    op.drop_index("ix_sessions_last_seen_at", table_name="sessions")
    op.drop_index("ix_sessions_created_at", table_name="sessions")
    op.drop_column("sessions", "last_seen_at")
    op.drop_column("sessions", "created_at")
