from __future__ import annotations

import enum
import random
import string
import uuid

from sqlalchemy import String, ForeignKey, Enum
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.entities.users.user import User
from app.models.mixins import TimeStampAuthMixin, DynamicLinkAuthMixin
from app.permissions import PermissionRole


def generate_public_code(length: int = 6) -> str:
    alphabet = string.ascii_uppercase + string.ascii_lowercase + string.digits
    return "".join(random.choices(alphabet, k=length))


class DepartmentEnum(enum.Enum):
    ALPHA = "Alpha"
    BETA = "Beta"


class TeamLead(User, TimeStampAuthMixin, DynamicLinkAuthMixin):
    __tablename__ = "team_leads"

    id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )

    public_code: Mapped[str] = mapped_column(
        String(16),
        unique=True,
        nullable=False,
        index=True,
        default=lambda: generate_public_code(6),
    )

    department: Mapped[DepartmentEnum | None] = mapped_column(
        Enum(DepartmentEnum, name="department_enum"),
        nullable=True,
    )

    workers: Mapped[list["Worker"]] = relationship(
        "Worker",
        back_populates="team_lead",
        foreign_keys="Worker.team_lead_id",
        passive_deletes=True,
    )

    join_requests: Mapped[list["TeamLeadJoinRequest"]] = relationship(
        "TeamLeadJoinRequest",
        back_populates="team_lead",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    __mapper_args__ = {
        "inherit_condition": id == User.id,
        "polymorphic_identity": PermissionRole.TEAM_LEAD,
    }

    def __repr__(self) -> str:
        return f"TeamLead(id={self.id}, username={self.username})"