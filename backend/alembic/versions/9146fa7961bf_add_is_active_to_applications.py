"""add is_active to applications

Revision ID: 9146fa7961bf
Revises: 8b9337ed774c
Create Date: 2026-02-20 10:35:54.593596

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '9146fa7961bf'
down_revision: Union[str, Sequence[str], None] = '8b9337ed774c'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade():
	return
def downgrade() -> None:
	return 

