from datetime import datetime
from uuid import UUID
from app.schemas import SchemaBase
from pydantic import BaseModel, ConfigDict, Field
from app.models.entities.credits.credit_reminder import ReminderStatus
from typing import Optional


class CreditReminderBase(SchemaBase):
    remind_at: datetime | None = None
    comment: str | None = Field(default=None, max_length=5000)


class CreditReminderUpsertIn(CreditReminderBase):
    pass


class CreditReminderUpdateStatusIn(BaseModel):
    status: ReminderStatus


class CreditReminderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    credit_id: UUID
    created_by: UUID
    remind_at: datetime | None
    status: ReminderStatus
    comment: str | None
    created_at: datetime


class CreditReminderShortOut(SchemaBase):
    id: UUID
    credit_id: UUID
    created_by: UUID
    remind_at: Optional[datetime] = None
    status: ReminderStatus
    comment: Optional[str] = None
    created_at: datetime
