import uuid
from datetime import datetime

from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, CheckConstraint, DateTime, BigInteger
from sqlalchemy.dialects.postgresql import JSONB, UUID as PGUUID

from app.models.mixins import UUIDMixin, SoftDeleteMixin, TimeStampMixin
from db.session import Base


class Application(Base, UUIDMixin, SoftDeleteMixin, TimeStampMixin):
    """
    Single credits application submitted by a Telegram user.
    Stores canonical JSON data from Wizard.
    """

    __tablename__ = "applications"

    __table_args__ = (
        CheckConstraint(
            "(taken_at_worker IS NULL) OR (worker_id IS NOT NULL)",
            name="ck_application_worker_ts"
        ),
        CheckConstraint(
            "(taken_at_broker IS NULL) OR (broker_id IS NOT NULL)",
            name="ck_application_broker_ts"
        ),
    )

    telegram_id: Mapped[BigInteger] = mapped_column(
        BigInteger,
        index=True,
        nullable=False
    )

    # ---------------------------------------------------------
    # Worker assignment
    # ---------------------------------------------------------
    worker_id: Mapped[uuid.UUID | None] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("workers.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )

    worker: Mapped["Worker"] = relationship(
        "Worker",
        foreign_keys=[worker_id],
        back_populates="applications"
    )

    taken_at_worker: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    # ---------------------------------------------------------
    # Broker assignment
    # ---------------------------------------------------------
    broker_id: Mapped[uuid.UUID | None] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("brokers.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )

    broker: Mapped["Broker"] = relationship(
        "Broker",
        foreign_keys=[broker_id],
        back_populates="applications"
    )

    taken_at_broker: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    # ---------------------------------------------------------
    # Main application data sent from Wizard (canonical)
    # ---------------------------------------------------------
    data: Mapped[dict] = mapped_column(JSONB, nullable=False)

    # ---------------------------------------------------------
    # Credit history (if needed)
    # ---------------------------------------------------------
    credit: Mapped["Credit | None"] = relationship(
        "Credit",
        back_populates="application",
        uselist=False,
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    files: Mapped[list["ApplicationFile"]] = relationship(
        "ApplicationFile",
        backref="application",
        cascade="all, delete-orphan",
        passive_deletes=True
    )

    is_active: Mapped[bool] = mapped_column(
        default=True,
        nullable=False
    )

    @hybrid_property
    def full_name(self) -> str | None:
        return (self.data or {}).get("full_name")

    @hybrid_property
    def phone(self) -> str | None:
        return (self.data or {}).get("phone")

    @hybrid_property
    def email(self) -> str | None:
        return (self.data or {}).get("email")

    @hybrid_property
    def worker_username(self) -> str | None:
        return self.worker.username if self.worker else None

    @hybrid_property
    def broker_username(self) -> str | None:
        return self.broker.username if self.broker else None

    def __repr__(self):
        return f"<Application id={self.id} telegram={self.telegram_id}>"
