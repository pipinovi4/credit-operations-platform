"""Add additional field to telegram_user contry.

Revision ID: fc96f7a236fa
Revises: d9b913f40b43
Create Date: 2026-03-16 12:05:48.995633

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'fc96f7a236fa'
down_revision: Union[str, Sequence[str], None] = 'd9b913f40b43'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
	pass

def downgrade() -> None:
	pass
