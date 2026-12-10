"""persistent preferences and collection

Revision ID: 20261209_0002
Revises: 20261209_0001
Create Date: 2026-12-09
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "20261209_0002"
down_revision: Union[str, Sequence[str], None] = "20261209_0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("progress", sa.Column("collection_ids", sa.Text(), nullable=True))
    op.add_column("progress", sa.Column("avatar_theme", sa.String(length=40), nullable=True))
    op.add_column("progress", sa.Column("notifications_enabled", sa.Boolean(), nullable=True))
    op.execute("UPDATE progress SET collection_ids = '' WHERE collection_ids IS NULL")
    op.execute("UPDATE progress SET avatar_theme = 'aurora' WHERE avatar_theme IS NULL")
    op.execute("UPDATE progress SET notifications_enabled = 1 WHERE notifications_enabled IS NULL")


def downgrade() -> None:
    op.drop_column("progress", "notifications_enabled")
    op.drop_column("progress", "avatar_theme")
    op.drop_column("progress", "collection_ids")
