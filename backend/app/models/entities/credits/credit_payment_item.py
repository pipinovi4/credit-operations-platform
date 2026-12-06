from __future__ import annotations
from datetime import date
from uuid import UUID, uuid4

from sqlalchemy import ForeignKey, Numeric, Date, String, Integer, text
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from db.session import Base


class CreditPaymentItem(Base):
    __tablename__ = "credit_payment_items"

    id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        primary_key=True,
        default=uuid4,
        server_default=text("gen_random_uuid()"),
        nullable=False,
    )

    credit_id: Mapped[UUID] = mapped_column(
        ForeignKey("credits.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    bank_name: Mapped[str] = mapped_column(String(120), nullable=False)

    bank_approved_amount: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)

    bank_monthly_payment: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)

    bank_payment_date: Mapped[date] = mapped_column(Date(), nullable=False)

    # order (when relevant to the UI)
    order_idx: Mapped[int] = mapped_column(Integer(), nullable=False, default=0)

    credit: Mapped["Credit"] = relationship(
        "Credit",
        back_populates="payment_items",
        foreign_keys=[credit_id],
    )
