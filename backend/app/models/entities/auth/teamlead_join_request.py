from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Enum, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID as PGUUID

from app.models.mixins.timestamp import TimeStampMixin
from app.types.entities.teamlead import TeamLeadJoinRequestStatus
from db.session import Base

if TYPE_CHECKING:
    from app.models.entities.users.teamlead import TeamLead
    from app.models.entities.users.worker import Worker


class TeamLeadJoinRequest(Base, TimeStampMixin):
    __tablename__ = "team_lead_join_requests"

    id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    team_lead_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("team_leads.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    worker_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("workers.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    status: Mapped[TeamLeadJoinRequestStatus] = mapped_column(
        Enum(
            TeamLeadJoinRequestStatus,
            name="team_lead_join_request_status_enum",
        ),
        nullable=False,
        default=TeamLeadJoinRequestStatus.PENDING,
        index=True,
    )

    team_lead: Mapped["TeamLead"] = relationship(
        "TeamLead",
        back_populates="join_requests",
        foreign_keys=[team_lead_id],
    )

    worker: Mapped["Worker"] = relationship(
        "Worker",
        back_populates="team_lead_join_requests",
        foreign_keys=[worker_id],
    )
