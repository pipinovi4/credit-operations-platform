from __future__ import annotations

from datetime import datetime
from typing import Optional, List, TYPE_CHECKING
from pydantic import BaseModel, Field, EmailStr
from uuid import UUID

from app.models.entities.users.worker import DepartmentEnum
from app.permissions import PermissionRole
from app.schemas import SchemaBase
from app.schemas.entities.users.user_schema import UserSchema

if TYPE_CHECKING:
    from app.schemas.entities.applications.application_schema import ApplicationShort  # noqa 401
    from app.schemas.entities.credits.credit_schema import CreditShort  # noqa 401


class WorkerBase(UserSchema.Base):
    username: str = Field(..., description="Unique internal username")


class WorkerCreate(UserSchema.Create):
    username: str = Field(..., description="Unique internal username")
    department: DepartmentEnum

class WorkerUpdate(BaseModel):
    username: Optional[str] = Field(None)
    email: Optional[EmailStr] = None


class WorkerOut(WorkerBase):
    applications: Optional[List["ApplicationShort"]] = Field(default_factory=list)
    credits: Optional[List["CreditShort"]] = Field(default_factory=list)
    role: PermissionRole = Field(..., description="User role")
    public_code: str
    is_deleted: bool = False


class WorkerWebRegisterResponse(UserSchema.Base):
    id: UUID
    email: EmailStr
    username: Optional[str]
    public_code: str


class WorkerShort(SchemaBase):
    id: UUID
    username: str
    email: EmailStr
    public_code: str
    is_deleted: bool = False


class WorkerAdminOut(SchemaBase):
    id: UUID
    public_code: str
    email: EmailStr
    username: str
    department: DepartmentEnum
    created_at: datetime
    is_deleted: bool = False


class WorkerSchema:
    Base = WorkerBase
    Create = WorkerCreate
    Update = WorkerUpdate
    Out = WorkerOut
    Short = WorkerShort
    WebRegisterResponse = WorkerWebRegisterResponse


# resolve forward refs without circular imports at import time
from importlib import import_module

_broker_mod = import_module("app.schemas.entities.applications.application_schema")
globals()["ApplicationShort"] = _broker_mod.ApplicationSchema.Short
_broker_mod = import_module("app.schemas.entities.credits.credit_schema")
globals()["CreditShort"] = _broker_mod.CreditSchema.Short
