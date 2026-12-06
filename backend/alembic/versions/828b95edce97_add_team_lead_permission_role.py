"""add team lead permission role

Revision ID: 828b95edce97
Revises: f0485176d6f5
Create Date: 2026-05-11 09:48:05.711896

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '828b95edce97'
down_revision: Union[str, Sequence[str], None] = 'f0485176d6f5'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("ALTER TYPE permissionrole ADD VALUE IF NOT EXISTS 'TEAM_LEAD'")


def downgrade() -> None:
    pass
