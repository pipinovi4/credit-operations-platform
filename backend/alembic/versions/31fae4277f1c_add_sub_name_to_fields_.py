"""Add sub name to fields CreditPaymentItem like a bank_

Revision ID: 31fae4277f1c
Revises: 4acbc4c7011f
Create Date: 2026-02-28 17:05:36.346268

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '31fae4277f1c'
down_revision: Union[str, Sequence[str], None] = '4acbc4c7011f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
	return

def downgrade() -> None:
	return
