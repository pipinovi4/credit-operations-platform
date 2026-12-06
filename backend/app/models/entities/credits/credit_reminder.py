from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from uuid import UUID, uuid4

from sqlalchemy import ForeignKey, DateTime, Text, text, Enum, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db.session import Base


class ReminderStatus(StrEnum):
    NEW = "new"
    IN_PROGRESS = "in_progress"
    DONE = "done"
    OVERDUE = "overdue"


class CreditReminder(Base):
    __tablename__ = "credit_reminders"

    __table_args__ = (
        UniqueConstraint(
            "credit_id",
            "created_by",
            name="uq_credit_reminders_credit_id_created_by",
        ),
    )

    id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
        server_default=text("gen_random_uuid()"),
    )

    credit_id: Mapped[UUID] = mapped_column(
        ForeignKey("credits.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    created_by: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    remind_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    status: Mapped[ReminderStatus] = mapped_column(
        Enum(
            ReminderStatus,
            name="reminder_status",
            values_callable=lambda enum_cls: [item.value for item in enum_cls],
        ),
        default=ReminderStatus.NEW,
        server_default=ReminderStatus.NEW.value,
        nullable=False,
    )

    comment: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=text("now()"),
        nullable=False,
    )

    credit = relationship(
        "Credit",
        back_populates="reminders",
    )

    creator = relationship(
        "User",
        back_populates="credit_reminders",
        foreign_keys=[created_by],
    )