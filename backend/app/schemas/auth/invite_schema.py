# backend/app/schemas/auth/invite_schema.py
from datetime import datetime, UTC, timedelta
from pydantic import Field
from typing import Optional

from app.permissions import PermissionRole
from app.schemas import SchemaBase


class InviteInfoOut(SchemaBase):
    """
    Response from GET /auth/invite/<role>/<token>

    • role        — role assigned to the invite
    • expires_at  — UTC time when the link expires
    """
    role: PermissionRole = Field(..., description="Role for which the invite was issued")
    expires_at: datetime = Field(..., description="UTC time when the invite expires")

def default_expiration():
    return datetime.now(UTC) + timedelta(hours=24)

class InviteIn(SchemaBase):
    role: PermissionRole = Field(..., description="Role for which the invite was issued")
    expires_at: Optional[datetime] = Field(
        default_factory=default_expiration,
        description="UTC time when the invite expires; defaults to 24 hours from now."
    )

class InviteOut(SchemaBase):
    raw: str = Field(...)
