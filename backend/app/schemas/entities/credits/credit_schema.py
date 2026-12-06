from __future__ import annotations

from datetime import datetime

from app.schemas.entities.credits.credit_reminder import CreditReminderShortOut
from typing import Optional, List, Dict
from uuid import UUID

from pydantic import BaseModel, Field

from app.models.entities.credits.credit import CreditStatus
from app.schemas import SchemaBase
from app.schemas.entities.credits.credit_payment_item import CreditPaymentItemOut


class CreditBase(SchemaBase):
    approved_amount: Optional[float] = Field(
        None, description="Approved amount (set by an administrator)"
    )
    monthly_payment: Optional[float] = Field(
        None, description="Monthly payment"
    )
    bank_name: Optional[str] = Field(
        None, description="Bank name"
    )
    first_payment_date: Optional[datetime] = Field(
        None, description="First payment date"
    )
    broker_amount: Optional[float] = Field(None, description="Broker amount")
    total_amount: Optional[float] = Field(None, description="Total issued")
    status: CreditStatus = Field(..., description="Application status")
    comment: Optional[str] = Field(None, description="Single text comment")


class CreditCreate(SchemaBase):
    application_id: UUID


class CreditUpdate(SchemaBase):
    approved_amount: Optional[float] = None
    monthly_payment: Optional[float] = None
    bank_name: Optional[str] = None
    first_payment_date: Optional[datetime] = None
    broker_amount: Optional[float] = None
    total_amount: Optional[float] = None
    status: Optional[CreditStatus] = None
    comment: Optional[str] = None
    broker_id: Optional[UUID] = None
    worker_id: Optional[UUID] = None


class CreditStatusUpdate(SchemaBase):
    status: CreditStatus


class CreditCommentIn(SchemaBase):
    text: str = Field(..., min_length=1)


class CreditShort(SchemaBase):
    id: UUID
    application_id: UUID
    broker_id: Optional[UUID] = None
    worker_id: Optional[UUID] = None
    full_name: Optional[str] = None
    phone: Optional[str] = None
    approved_amount: Optional[float] = None
    monthly_payment: Optional[float] = None
    broker_amount: Optional[float] = None
    total_amount: Optional[float] = None
    bank_name: Optional[str] = None
    first_payment_date: Optional[datetime] = None
    status: CreditStatus
    issued_at: datetime

class DashboardCreditShort(CreditShort):
    worker_username: str | None = None
    broker_username: str | None = None

class CreditOut(CreditBase):
    id: UUID
    application_id: UUID
    broker_id: Optional[UUID] = None
    worker_id: Optional[UUID] = None
    full_name: Optional[str] = None
    phone: Optional[str] = None
    comments: Optional[str] = None
    issued_at: datetime
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    broker_amount: Optional[float] = None
    total_amount: Optional[float] = None
    approved_amount: Optional[float] = None
    is_deleted: bool
    payment_items: List[CreditPaymentItemOut] = []

class CreditBrokerAmountUpdate(SchemaBase):
    broker_amount: float = Field(..., ge=0, description="Broker amount")

class AdminPaginatedCreditsOut(SchemaBase):
    credits: List[CreditShort]
    total: int


class BrokerPaginatedCreditsOut(SchemaBase):
    credits: List[CreditShort]
    total: int

class DashboardBrokerPaginatedCreditsOut(SchemaBase):
    credits: List[DashboardCreditShort]
    total: int

class WorkerPaginatedCreditsOut(SchemaBase):
    credits: List[CreditShort]
    total: int


class CreditsCountByStatusOut(BaseModel):
    counts: Dict[CreditStatus, int]

class AdminCreditShortWithReminder(CreditShort):
    my_reminder: Optional[CreditReminderShortOut] = None
    worker_username: str | None = None
    broker_username: str | None = None


class AdminPaginatedCreditsWithReminderOut(SchemaBase):
    credits: List[AdminCreditShortWithReminder]
    total: int

class CreditSchema:
    Base = CreditBase
    Create = CreditCreate
    Update = CreditUpdate
    StatusUpdate = CreditStatusUpdate
    CommentIn = CreditCommentIn
    Out = CreditOut
    Short = CreditShort

    AdminShortWithReminder = AdminCreditShortWithReminder
    AdminPaginatedWithReminderOut = AdminPaginatedCreditsWithReminderOut

    AdminPaginatedOut = AdminPaginatedCreditsOut
    BrokerPaginatedOut = BrokerPaginatedCreditsOut
    WorkerPaginatedOut = WorkerPaginatedCreditsOut