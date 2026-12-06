# backend/app/schemas/entities/application_schema.py
from __future__ import annotations

from datetime import datetime
from typing import Optional, List, Dict, Any
from uuid import UUID

from pydantic import Field, AliasChoices, AliasPath
from app.schemas import SchemaBase


# ─────────────────────────────
# BASE SECTION
# ─────────────────────────────

class ApplicationBase(SchemaBase):
    id: UUID
    telegram_id: int

    worker_id: Optional[UUID] = None
    broker_id: Optional[UUID] = None

    taken_at_worker: Optional[datetime] = None
    taken_at_broker: Optional[datetime] = None

    data: Dict[str, Any] = Field(..., description="Canonical wizard answers")


class ApplicationCreate(SchemaBase):
    telegram_id: int
    data: Dict[str, Any]
    access_code: str | None


class ApplicationUpdate(SchemaBase):
    data: Optional[Dict[str, Any]] = None
    # worker_id: Optional[UUID] = None
    # broker_id: Optional[UUID] = None
    # taken_at_worker: Optional[datetime] = None
    # taken_at_broker: Optional[datetime] = None


# ─────────────────────────────
# OUTPUTS FOR EACH ROLE
# ─────────────────────────────

class ApplicationOut(ApplicationBase):
    pass


class ApplicationShort(SchemaBase):
    id: UUID
    full_name: str
    phone: str
    email: str


class WorkerApplicationNewToday(SchemaBase):
    id: UUID
    taken_at_worker: datetime


class BrokerApplicationNewToday(SchemaBase):
    id: UUID
    taken_at_broker: datetime


class ApplicationNewToday(SchemaBase):
    id: UUID
    created_at: datetime


class ApplicationWorkerOut(SchemaBase):
    id: UUID
    data: Dict[str, Any]
    taken_at_worker: Optional[datetime] = None
    is_deleted: bool = False


class ApplicationWorkerOutFilter(SchemaBase):
    id: UUID
    data: Dict[str, Any]
    is_deleted: bool = False


class ApplicationBrokerOut(SchemaBase):
    id: UUID
    data: Dict[str, Any]
    taken_at_broker: Optional[datetime] = None
    is_deleted: bool = False


class ApplicationBrokerOutFilter(SchemaBase):
    id: UUID
    data: Dict[str, Any]
    is_deleted: bool = False


class ApplicationAdminOut(SchemaBase):
    id: UUID
    telegram_id: int
    data: Dict[str, Any]
    taken_at_worker: Optional[datetime] = None
    taken_at_broker: Optional[datetime] = None
    created_at: datetime
    is_deleted: bool = False
    worker_username: str | None = Field(
        default=None,
        validation_alias=AliasChoices('worker_username', AliasPath('worker', 'username'))
    )
    broker_username: str | None = Field(
        default=None,
        validation_alias=AliasChoices('broker_username', AliasPath('broker', 'username'))
    )


class DashboardApplicationAdminOut(SchemaBase):
    id: UUID
    telegram_id: int
    data: Dict[str, Any]
    taken_at_worker: Optional[datetime] = None
    taken_at_broker: Optional[datetime] = None
    created_at: datetime
    is_deleted: bool = False
    worker_username: str | None = Field(
        default=None,
        validation_alias=AliasChoices('worker_username', AliasPath('worker', 'username'))
    )
    broker_username: str | None = Field(
        default=None,
        validation_alias=AliasChoices('broker_username', AliasPath('broker', 'username'))
    )


class ApplicationAdminAnalyzeOut(SchemaBase):
    id: UUID
    telegram_id: int
    data: Dict[str, Any]
    worker_username: str | None = None
    broker_username: str | None = None
    created_at: datetime
    is_deleted: bool = False


# ─────────────────────────────
# PAGINATION
# ─────────────────────────────

class AdminPaginatedApplicationsOut(SchemaBase):
    applications: List[ApplicationAdminOut]
    total: int


class DashboardAdminPaginatedApplicationsOut(SchemaBase):
    applications: List[DashboardApplicationAdminOut]
    total: int


class WorkerPaginatedApplicationsOut(SchemaBase):
    applications: List[ApplicationWorkerOut]
    total: int


class BrokerPaginatedApplicationsOut(SchemaBase):
    applications: List[ApplicationBrokerOut]
    total: int


# ─────────────────────────────
# COMPACT CREDIT MODEL (imported for typing)
# ─────────────────────────────
class CreditShort(SchemaBase):
    id: UUID
    amount: float
    status: str
    issued_at: datetime


# ─────────────────────────────
# WRAPPER (ONE ENTRY POINT FOR ALL SCHEMAS)
# ─────────────────────────────

class ApplicationSchema:
    Base = ApplicationBase
    Create = ApplicationCreate
    Update = ApplicationUpdate
    Out = ApplicationOut
    Short = ApplicationShort
    WorkerNewToday = WorkerApplicationNewToday
    BrokerNewToday = BrokerApplicationNewToday
    WorkerOut = ApplicationWorkerOut
    BrokerOut = ApplicationBrokerOut
    AdminOut = ApplicationAdminOut

    AdminPaginatedOut = AdminPaginatedApplicationsOut
    WorkerPaginatedOut = WorkerPaginatedApplicationsOut
    BrokerPaginatedOut = BrokerPaginatedApplicationsOut
