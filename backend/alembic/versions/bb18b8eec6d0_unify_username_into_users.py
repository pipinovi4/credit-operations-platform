"""unify username into users.

Revision ID: bb18b8eec6d0
Revises: 6a8930d9a3d9
Create Date: 2026-02-27 16:39:02.081743

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'bb18b8eec6d0'
down_revision: Union[str, Sequence[str], None] = '6a8930d9a3d9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
	return 

def downgrade():
	return 
