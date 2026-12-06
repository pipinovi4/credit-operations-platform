# backend/app/schemas/entities/broker_schema.py
from __future__ import annotations

from typing import Optional, List, Type, TYPE_CHECKING
from pydantic import BaseModel, Field, EmailStr
from datetime import datetime
from uuid import UUID

from app.permissions import PermissionRole
from app.schemas import SchemaBase
from app.schemas.entities.users.user_schema import UserSchema

if TYPE_CHECKING:
    from app.schemas.entities.applications.application_schema import ApplicationShort # noqa 401
    from app.schemas.entities.credits.credit_schema import CreditShort # noqa 401

class BrokerBase(UserSchema.Base):
    """
    Shared schema for the Broker entity.
    """
    company_name: Optional[str] = None
    region: Optional[List[str]] = None


class BrokerCreate(UserSchema.Create):
    username: str = Field(..., description="Unique internal username")
    company_name: str = None
    region: List[str] = None
    payout_account: str = None

class BrokerUpdate(SchemaBase):
    username: Optional[str] = None
    company_name: Optional[str] = None
    region: Optional[List[str]] = None
    email: Optional[EmailStr] = None
    payout_account: Optional[str] = None


class BrokerOut(SchemaBase):
    """
    Public-facing schema for returning Broker data (full view).
    """
    applications: Optional[List[ApplicationShort]] = Field(default_factory=list)
    credits: Optional[List[CreditShort]] = Field(default_factory=list)
    role: PermissionRole
    username: str = Field(..., description="Unique internal username")
    payout_account: Optional[str] = None
    company_name: Optional[str] = None
    region: Optional[List[str]] = None
    is_deleted: bool = False


class BrokerWebRegisterResponse(UserSchema.Base):
    """
    Returned after broker is created via web.
    """
    id: UUID
    email: EmailStr
    username: str = Field(..., description="Unique internal username")
    company_name: Optional[str]
    region: Optional[List[str]]
    payout_account: Optional[str] = None


class BrokerShort(SchemaBase):
    id: UUID
    email: EmailStr
    username: str = Field(..., description="Unique internal username")
    company_name: Optional[str] = None
    region: Optional[List[str]] = None
    payout_account: Optional[str] = None
    is_deleted: bool = False


class BrokerAdminOut(SchemaBase):
    id: UUID
    email: EmailStr
    username: str = Field(..., description="Unique internal username")
    company_name: str
    region: List[str]
    payout_account: Optional[str] = None
    created_at: datetime
    is_deleted: bool = False


class BrokerSchema:
    Base: Type[BaseModel] = BrokerBase
    Create: Type[BaseModel] = BrokerCreate
    Update: Type[BaseModel] = BrokerUpdate
    Out: Type[BaseModel] = BrokerOut
    Short: Type[BaseModel] = BrokerShort
    WebRegisterResponse: Type[BaseModel] = BrokerWebRegisterResponse

from importlib import import_module

_broker_mod = import_module("app.schemas.entities.applications.application_schema")
globals()["ApplicationShort"] = _broker_mod.ApplicationSchema.Short
_broker_mod = import_module("app.schemas.entities.credits.credit_schema")
globals()["CreditShort"] = _broker_mod.CreditSchema.Short