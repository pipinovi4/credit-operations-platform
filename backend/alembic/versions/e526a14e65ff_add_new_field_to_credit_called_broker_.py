"""Add new field to credits called broker_amount and also create new hybrid property remaining_amount.

Revision ID: e526a14e65ff
Revises: ca41d08a53e9
Create Date: 2026-03-19 10:28:49.326286

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'e526a14e65ff'
down_revision: Union[str, Sequence[str], None] = 'ca41d08a53e9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass

def downgrade() -> None:
    pass