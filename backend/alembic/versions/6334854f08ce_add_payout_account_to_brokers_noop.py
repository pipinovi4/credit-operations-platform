"""add payout account to brokers

Revision ID: 6334854f08ce
Revises: d389b757ec2e
Create Date: 2026-05-09 09:31:01.195711

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '6334854f08ce'
down_revision: Union[str, Sequence[str], None] = 'd389b757ec2e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
