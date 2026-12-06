"""Make list of banks for credits.

Revision ID: cf92afc26ab7
Revises: bb18b8eec6d0
Create Date: 2026-02-27 20:47:26.478539

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'cf92afc26ab7'
down_revision: Union[str, Sequence[str], None] = 'bb18b8eec6d0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
