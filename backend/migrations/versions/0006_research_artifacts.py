"""Add typed research artifacts and traceability links.

Revision ID: 0006_research_artifacts
Revises: 0005_session_inventory
"""
from alembic import op
import sqlalchemy as sa

revision = "0006_research_artifacts"
down_revision = "0005_session_inventory"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "research_artifacts",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("logical_id", sa.String(36), nullable=False),
        sa.Column("organization_id", sa.String(36), sa.ForeignKey("organizations.id"), nullable=False),
        sa.Column("project_id", sa.String(36), sa.ForeignKey("research_projects.id"), nullable=False),
        sa.Column("artifact_type", sa.String(24), nullable=False),
        sa.Column("title", sa.String(240), nullable=False),
        sa.Column("content", sa.Text(), nullable=False, server_default=""),
        sa.Column("status", sa.String(24), nullable=False, server_default="draft"),
        sa.Column("version", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("structured_data", sa.Text(), nullable=False, server_default="{}"),
        sa.Column("provenance", sa.Text(), nullable=False, server_default="{}"),
        sa.Column("created_by", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("supersedes_id", sa.String(36), sa.ForeignKey("research_artifacts.id"), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("logical_id", "version", name="uq_research_artifact_version"),
    )
    op.create_index(
        "ix_research_artifacts_org_project_type",
        "research_artifacts",
        ["organization_id", "project_id", "artifact_type"],
    )
    op.create_index("ix_research_artifacts_logical_id", "research_artifacts", ["logical_id"])

    op.create_table(
        "research_artifact_links",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("organization_id", sa.String(36), sa.ForeignKey("organizations.id"), nullable=False),
        sa.Column("project_id", sa.String(36), sa.ForeignKey("research_projects.id"), nullable=False),
        sa.Column("source_artifact_id", sa.String(36), sa.ForeignKey("research_artifacts.id", ondelete="CASCADE"), nullable=False),
        sa.Column("target_artifact_id", sa.String(36), sa.ForeignKey("research_artifacts.id", ondelete="CASCADE"), nullable=False),
        sa.Column("relation_type", sa.String(32), nullable=False),
        sa.Column("created_by", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.UniqueConstraint("source_artifact_id", "target_artifact_id", "relation_type", name="uq_research_artifact_link"),
        sa.CheckConstraint("source_artifact_id <> target_artifact_id", name="ck_research_artifact_link_not_self"),
    )
    op.create_index("ix_research_artifact_links_project", "research_artifact_links", ["project_id"])


def downgrade() -> None:
    op.drop_index("ix_research_artifact_links_project", table_name="research_artifact_links")
    op.drop_table("research_artifact_links")
    op.drop_index("ix_research_artifacts_logical_id", table_name="research_artifacts")
    op.drop_index("ix_research_artifacts_org_project_type", table_name="research_artifacts")
    op.drop_table("research_artifacts")
