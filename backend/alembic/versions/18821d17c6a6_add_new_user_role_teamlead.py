"""Add new user role TeamLead.

Revision ID: 18821d17c6a6
Revises: ebc8220b7f28
Create Date: 2026-05-11 09:17:46.602912

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision: str = "18821d17c6a6"
down_revision: Union[str, Sequence[str], None] = "ebc8220b7f28"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


department_enum = postgresql.ENUM(
    "ALPHA",
    "BETA",
    name="department_enum",
    create_type=False,
)


def upgrade() -> None:
    op.create_table(
        "team_leads",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("public_code", sa.String(length=16), nullable=False),
        sa.Column("department", department_enum, nullable=True),
        sa.Column("last_login_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("dynamic_login_token", sa.String(length=64), nullable=True),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("is_used", sa.Boolean(), nullable=False),
        sa.ForeignKeyConstraint(["id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(
        op.f("ix_team_leads_public_code"),
        "team_leads",
        ["public_code"],
        unique=True,
    )

    op.add_column(
        "workers",
        sa.Column("team_lead_id", sa.UUID(), nullable=True),
    )

    op.create_index(
        op.f("ix_workers_team_lead_id"),
        "workers",
        ["team_lead_id"],
        unique=False,
    )

    op.create_foreign_key(
        "fk_workers_team_lead_id_team_leads",
        "workers",
        "team_leads",
        ["team_lead_id"],
        ["id"],
        ondelete="SET NULL",
    )


def downgrade() -> None:
    op.drop_constraint(
        "fk_workers_team_lead_id_team_leads",
        "workers",
        type_="foreignkey",
    )

    op.drop_index(
        op.f("ix_workers_team_lead_id"),
        table_name="workers",
    )

    op.drop_column("workers", "team_lead_id")

    op.drop_index(
        op.f("ix_team_leads_public_code"),
        table_name="team_leads",
    )

    op.drop_table("team_leads")
