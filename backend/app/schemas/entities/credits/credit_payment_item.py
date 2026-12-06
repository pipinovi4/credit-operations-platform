# app/schemas/credit_payment_item.py
from __future__ import annotations
from datetime import date
from typing import Optional
from uuid import UUID
from pydantic import ConfigDict, Field
from app.schemas import SchemaBase


class CreditPaymentItemBase(SchemaBase):
    bank_name: str = Field(..., max_length=120)
    bank_approved_amount: float
    bank_monthly_payment: float
    bank_payment_date: date
    order_idx: int = 0


class CreditPaymentItemCreate(CreditPaymentItemBase):
    pass


class CreditPaymentItemUpdate(SchemaBase):
    # partial update
    bank_name: Optional[str] = Field(None, max_length=120)
    bank_approved_amount: Optional[float] = None
    bank_monthly_payment: Optional[float] = None
    bank_payment_date: Optional[date] = None
    order_idx: Optional[int] = None


class CreditPaymentItemOut(CreditPaymentItemBase):
    id: UUID