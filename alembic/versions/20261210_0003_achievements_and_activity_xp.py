"""persistent achievements and activity xp

Revision ID: 20261210_0003
Revises: 20261209_0002
Create Date: 2026-12-10
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "20261210_0003"
down_revision: Union[str, Sequence[str], None] = "20261209_0002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("progress", sa.Column("achievement_ids", sa.Text(), nullable=True))
    op.add_column("activity_records", sa.Column("xp", sa.Integer(), nullable=True))
    op.execute("UPDATE progress SET achievement_ids = '' WHERE achievement_ids IS NULL")
    op.execute("UPDATE activity_records SET xp = 0 WHERE xp IS NULL")


def downgrade() -> None:
    op.drop_column("activity_records", "xp")
    op.drop_column("progress", "achievement_ids")
