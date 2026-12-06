"""Remove amount field for Credit model.

Revision ID: 4acbc4c7011f
Revises: a6ce4274c456
Create Date: 2026-02-28 13:24:35.208450

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '4acbc4c7011f'
down_revision: Union[str, Sequence[str], None] = 'a6ce4274c456'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
	pass

def downgrade() -> None:
	pass
