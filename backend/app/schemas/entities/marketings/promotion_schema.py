from __future__ import annotations
from datetime import datetime
from typing import Optional
from pydantic import Field, computed_field
from uuid import UUID

from app.schemas import SchemaBase
from app.models.entities.marketing.promotion import PromotionEnum


# ───────────── BASE ─────────────
class PromotionBase(SchemaBase):
    promotion_type: PromotionEnum = Field(..., description="Promotion type (Alpha/Beta/General)")
    description: str = Field(..., min_length=1, max_length=4000, description="Promotion text")
    is_active: bool = Field(default=True, description="Whether the promotion is active")


# ───────────── CREATE / UPDATE ─────────────
class PromotionCreate(PromotionBase):
    pass


class PromotionUpdate(SchemaBase):
    promotion_type: Optional[PromotionEnum] = None
    description: Optional[str] = Field(None, min_length=1, max_length=4000)
    is_active: Optional[bool] = None


# ───────────── OUT (full) ─────────────
class PromotionOut(PromotionBase):
    id: UUID
    created_at: datetime
    updated_at: datetime


# ───────────── OUT (compact for the widget) ─────────────
class PromotionSummaryOut(SchemaBase):
    id: UUID
    promotion_type: PromotionEnum
    is_active: bool
    created_at: datetime

    # create a short preview from the description
    description: str

    @computed_field  # type: ignore[misc]
    @property
    def snippet(self) -> str:
        txt = (self.description or "").strip()
        return (txt[:80] + "…") if len(txt) > 80 else txt


# ───────────── OUT (top workers) ─────────────
class TopWorkerOut(SchemaBase):
    worker_id: UUID
    username: str
    credits_sum_amount: float
    credits_count: int
