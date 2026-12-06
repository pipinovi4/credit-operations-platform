from __future__ import annotations

from datetime import datetime

from app.schemas.entities.applications.application_schema import ApplicationShort, ApplicationWorkerOut
from typing import Optional, List, TYPE_CHECKING
from pydantic import BaseModel, Field, EmailStr
from uuid import UUID

from app.models.entities.users.teamlead import DepartmentEnum
from app.permissions import PermissionRole
from app.schemas.base import SchemaBase
from app.schemas.entities.users.user_schema import UserSchema

if TYPE_CHECKING:
    from app.schemas.entities.users.worker_schema import WorkerShort  # noqa 401


class TeamLeadBase(UserSchema.Base):
    username: str = Field(..., description="Unique internal username")


class TeamLeadCreate(UserSchema.Create):
    username: str = Field(..., description="Unique internal username")
    department: DepartmentEnum | None = Field(
        None,
        description="Department TeamLead",
    )


class TeamLeadUpdate(BaseModel):
    username: Optional[str] = Field(None)
    email: Optional[EmailStr] = None
    department: Optional[DepartmentEnum] = None


class TeamLeadOut(TeamLeadBase):
    workers: Optional[List["WorkerShort"]] = Field(default_factory=list)
    role: PermissionRole = Field(..., description="User role")
    public_code: str
    department: Optional[DepartmentEnum] = None
    is_deleted: bool = False


class TeamLeadWebRegisterResponse(UserSchema.Base):
    id: UUID
    email: EmailStr
    username: Optional[str]
    public_code: str
    department: Optional[DepartmentEnum] = None


class TeamLeadShort(SchemaBase):
    id: UUID
    username: str
    email: EmailStr
    public_code: str
    department: Optional[DepartmentEnum] = None
    is_deleted: bool = False


class TeamLeadAdminOut(SchemaBase):
    id: UUID
    public_code: str
    email: EmailStr
    username: str
    department: Optional[DepartmentEnum] = None
    created_at: datetime
    is_deleted: bool = False

class TeamLeadPaginatedWorkersOut(SchemaBase):
    workers: list[WorkerShort]
    total: int

class TeamLeadPaginatedApplicationsOut(SchemaBase):
    applications: list[ApplicationWorkerOut]
    total: int

class TeamLeadSchema:
    Base = TeamLeadBase
    Create = TeamLeadCreate
    Update = TeamLeadUpdate
    Out = TeamLeadOut
    Short = TeamLeadShort
    AdminOut = TeamLeadAdminOut
    WebRegisterResponse = TeamLeadWebRegisterResponse


# resolve forward refs without circular imports at import time
from importlib import import_module

_worker_mod = import_module("app.schemas.entities.users.worker_schema")
globals()["WorkerShort"] = _worker_mod.WorkerSchema.Short