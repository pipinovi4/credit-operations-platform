from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.types.entities.teamlead import TeamLeadJoinRequestStatus


class TeamLeadLookupOut(BaseModel):
    id: UUID
    username: str
    email: str | None = None
    public_code: str
    department: str | None = None

    model_config = ConfigDict(from_attributes=True)


class TeamLeadJoinRequestCreateIn(BaseModel):
    public_code: str = Field(..., min_length=1, max_length=16)


class WorkerShortOut(BaseModel):
    id: UUID
    username: str
    email: str | None = None
    public_code: str | None = None
    department: str | None = None

    model_config = ConfigDict(from_attributes=True)


class TeamLeadShortOut(BaseModel):
    id: UUID
    username: str
    email: str | None = None
    public_code: str
    department: str | None = None

    model_config = ConfigDict(from_attributes=True)


class WorkerJoinRequestOut(BaseModel):
    id: UUID
    status: TeamLeadJoinRequestStatus
    created_at: datetime
    updated_at: datetime | None = None
    team_lead: TeamLeadShortOut

    model_config = ConfigDict(from_attributes=True)


class TeamLeadIncomingJoinRequestOut(BaseModel):
    id: UUID
    status: TeamLeadJoinRequestStatus
    created_at: datetime
    updated_at: datetime | None = None
    worker: WorkerShortOut

    model_config = ConfigDict(from_attributes=True)


class SimpleMessageOut(BaseModel):
    status: int = 200
    message: str

class TeamLeadPaginatedIncomingJoinRequestsOut(BaseModel):
    requests: list[TeamLeadIncomingJoinRequestOut]
    total: int