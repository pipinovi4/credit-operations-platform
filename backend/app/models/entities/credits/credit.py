from __future__ import annotations
from datetime import datetime
from enum import StrEnum
from uuid import UUID, uuid4

from sqlalchemy import ForeignKey, Numeric, Enum, DateTime, String, Text, text
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import relationship, Mapped, mapped_column

from db.session import Base
from app.models.mixins.soft_delete import SoftDeleteMixin


class CreditStatus(StrEnum):
    NEW = "new"
    APPROVED = (
        "approved"
    )
    REJECTED = "rejected"
    TREATMENT = "treatment"
    COMPLETED = "completed"


class Credit(Base, SoftDeleteMixin):
    __tablename__ = "credits"

    id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
        server_default=text("gen_random_uuid()"),
        nullable=False,
    )
    application_id: Mapped[UUID] = mapped_column(
        ForeignKey("applications.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
        unique=True,
    )
    broker_id: Mapped[UUID] = mapped_column(
        ForeignKey("brokers.id", ondelete="SET NULL"), nullable=True
    )
    worker_id: Mapped[UUID] = mapped_column(
        ForeignKey("workers.id", ondelete="SET NULL"), nullable=True
    )

    # financial parameters set only by an administrator after broker approval
    approved_amount: Mapped[float | None] = mapped_column(Numeric(12, 2), nullable=True)
    monthly_payment: Mapped[float | None] = mapped_column(Numeric(12, 2), nullable=True)
    bank_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    first_payment_date: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    broker_amount: Mapped[float | None] = mapped_column(Numeric(12, 2), nullable=True)
    total_amount: Mapped[float | None] = mapped_column(Numeric(12, 2), nullable=True)

    status: Mapped[CreditStatus] = mapped_column(
        Enum(CreditStatus, name="credit_status"),
        default=CreditStatus.NEW,
        nullable=False,
        index=True,
    )

    # issued_at: store naive UTC for stable Pydantic behavior
    issued_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=False),
        default=datetime.utcnow,
        nullable=False,
        index=True,
    )

    # single unrestricted-length comment that brokers and administrators can overwrite
    comment: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Relationships
    application = relationship(
        "Application",
        back_populates="credit",
        foreign_keys=[application_id],
    )

    broker = relationship(
        "Broker",
        back_populates="credits",
        foreign_keys=[broker_id],
    )

    worker = relationship(
        "Worker",
        back_populates="credits",
        foreign_keys=[worker_id],
    )

    payment_items = relationship(
        "CreditPaymentItem",
        back_populates="credit",
        cascade="all, delete-orphan",
        order_by="CreditPaymentItem.order_idx",
        passive_deletes=True,
    )

    reminders = relationship(
        "CreditReminder",
        back_populates="credit",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    @hybrid_property
    def full_name(self) -> str | None:
        app = self.application
        if not app:
            return None
        return app.full_name or (app.data or {}).get("full_name")

    @hybrid_property
    def phone(self) -> str | None:
        app = self.application
        if not app:
            return None
        return app.phone or (app.data or {}).get("phone")

    @hybrid_property
    def comments(self) -> str | None:
        return self.comment

    @hybrid_property
    def worker_username(self) -> str | None:
        return self.worker.username if self.worker else None

    @hybrid_property
    def broker_username(self) -> str | None:
        return self.broker.username if self.broker else None
