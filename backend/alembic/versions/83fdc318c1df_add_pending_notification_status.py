"""add pending notification status

Revision ID: 83fdc318c1df
Revises: a65511595458
Create Date: 2026-04-16 09:38:28.037993

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '83fdc318c1df'
down_revision: Union[str, Sequence[str], None] = 'a65511595458'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("ALTER TYPE notification_status ADD VALUE IF NOT EXISTS 'pending'")

def downgrade() -> None:
    """Downgrade schema."""
    pass
