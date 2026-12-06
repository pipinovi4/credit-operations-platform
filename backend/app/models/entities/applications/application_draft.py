from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import BigInteger, String, Integer, text
from sqlalchemy.dialects.postgresql import JSONB

from app.models.mixins import UUIDMixin, SoftDeleteMixin, TimeStampMixin
from db.session import Base


class ApplicationDraft(Base, UUIDMixin, SoftDeleteMixin, TimeStampMixin):
    __tablename__ = "applications_draft"

    telegram_id: Mapped[int] = mapped_column(
        BigInteger,
        index=True,
        nullable=False,
        unique=True,
    )

    # =========================================================
    # Wizard state
    # =========================================================
    lang: Mapped[str] = mapped_column(
        String(8),
        nullable=False,
        default="en",
        server_default="en",
    )

    country: Mapped[str] = mapped_column(
        String(8),
        nullable=False,
        default="US",
        server_default="US",
    )

    panel_mode: Mapped[str] = mapped_column(
        String(32),
        nullable=False,
        default="progress",
        server_default="progress",
    )

    current_step: Mapped[str | None] = mapped_column(
        String(128),
        nullable=True,
    )

    current_index: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        server_default="0",
    )

    # =========================================================
    # Wizard answers + queue snapshot
    # =========================================================
    data: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
        server_default=text("'{}'::jsonb"),
    )

    queue_state: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
        server_default=text("'{}'::jsonb"),
    )

    # =========================================================
    # UI STATE (Telegram messages references)
    # =========================================================
    ui_state: Mapped[dict[str, Any]] = mapped_column(
        JSONB,
        nullable=False,
        default=dict,
        server_default=text("'{}'::jsonb"),
    )

    def __repr__(self) -> str:
        return f"<ApplicationDraft id={self.id} telegram_id={self.telegram_id}>"