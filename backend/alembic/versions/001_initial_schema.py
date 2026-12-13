"""initial schema

Revision ID: 001
Revises:
Create Date: 2026-12-13
"""
from alembic import op
import sqlalchemy as sa

revision = "001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "snapshots",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("collected_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_table(
        "trending_entries",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("snapshot_id", sa.Integer(), sa.ForeignKey("snapshots.id"), nullable=False),
        sa.Column("rank", sa.SmallInteger(), nullable=False),
        sa.Column("topic_name", sa.Text(), nullable=False),
        sa.Column("heat_score", sa.BigInteger(), nullable=True),
        sa.Column("category", sa.Text(), nullable=True),
        sa.Column("is_breaking", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("is_anomaly", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("anomaly_type", sa.Text(), nullable=True),
        sa.Column("z_score", sa.Float(), nullable=True),
        sa.Column("rank_delta", sa.SmallInteger(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_trending_entries_topic_created", "trending_entries", ["topic_name", "created_at"])
    op.create_index("ix_trending_entries_snapshot_id", "trending_entries", ["snapshot_id"])


def downgrade() -> None:
    op.drop_index("ix_trending_entries_snapshot_id", table_name="trending_entries")
    op.drop_index("ix_trending_entries_topic_created", table_name="trending_entries")
    op.drop_table("trending_entries")
    op.drop_table("snapshots")
