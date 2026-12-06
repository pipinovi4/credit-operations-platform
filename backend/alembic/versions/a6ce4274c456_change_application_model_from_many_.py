"""Change Application model from many credits to singl.

Revision ID: a6ce4274c456
Revises: cf92afc26ab7
Create Date: 2026-02-28 11:37:53.442935

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = 'a6ce4274c456'
down_revision: Union[str, Sequence[str], None] = 'cf92afc26ab7'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
	return

def downgrade() -> None:
	return

