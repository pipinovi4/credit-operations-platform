# backend/app/schemas/entities/admin_schema.py

from typing import Optional, Type, Union
from pydantic import BaseModel, Field, EmailStr
from uuid import UUID

from app.permissions import PermissionRole
from app.schemas.entities.users.user_schema import UserSchema
from app.schemas.mixins import TimeStampAuthSchema, DynamicLinkAuthSchema


class AdminBase(UserSchema.Base, TimeStampAuthSchema, DynamicLinkAuthSchema):
    """
    Shared schema for the Admin entity.
    """

    username: Optional[str] = Field(
        ...,
        description="Friendly display name used in dashboards or logs",
    )


class AdminCreate(UserSchema.Create):
    """
    Schema for creating a new Admin.
    """
    username: Union[str, None] = Field(..., description="Updated friendly display name")

class AdminUpdate(UserSchema.Update):
    """
    Schema for updating an existing Admin.
    """

    username: Optional[str] = Field(..., description="Updated friendly display name")


class AdminOut(AdminBase):
    """
    Public schema for returning Admin data in API responses.
    """

    role: PermissionRole = Field(..., description="User role")


class AdminWebRegisterResponse(UserSchema.Base):
    id: UUID = Field(..., description="Unique broker ID")
    email: EmailStr = Field(..., description="Email used for login")
    username: str = Field(
        ..., description="Friendly display name for dashboard or logs"
    )


class AdminSchema:
    Base: Type[BaseModel] = AdminBase
    Create: Type[BaseModel] = AdminCreate
    Update: Type[BaseModel] = AdminUpdate
    Out: Type[BaseModel] = AdminOut
    WebRegisterResponse: Type[BaseModel] = AdminWebRegisterResponse
