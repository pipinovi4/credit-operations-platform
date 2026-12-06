from __future__ import annotations
from datetime import datetime
from typing import Optional, List, Any
from pydantic import HttpUrl
from uuid import UUID

from app.schemas import SchemaBase


# ───────────────────────────────────────────────────────────────────────
# BASE
# ───────────────────────────────────────────────────────────────────────
class ApplicationFileBase(SchemaBase):
    field_name: str
    url: str
    content_type: Optional[str] = None
    size: Optional[int] = None


# ───────────────────────────────────────────────────────────────────────
# CREATE (for creating a file record in the database)
# ───────────────────────────────────────────────────────────────────────
class ApplicationFileCreate(ApplicationFileBase):
    application_id: UUID


# ───────────────────────────────────────────────────────────────────────
# UPDATE (for PATCH)
# ───────────────────────────────────────────────────────────────────────
class ApplicationFileUpdate(SchemaBase):
    field_name: Optional[str] = None
    url: Optional[str] = None
    content_type: Optional[str] = None
    size: Optional[int] = None


# ───────────────────────────────────────────────────────────────────────
# OUT (full database model)
# ───────────────────────────────────────────────────────────────────────
class ApplicationFileOut(ApplicationFileBase):
    id: UUID
    is_deleted: bool
    deleted_at: Optional[datetime]
    created_at: datetime
    updated_at: Optional[datetime]


# ───────────────────────────────────────────────────────────────────────
# DASHBOARD VIEW (simplified for the frontend)
# ───────────────────────────────────────────────────────────────────────
class ApplicationFileDashboard(ApplicationFileOut):
    """
    A lightweight variant for cases requiring minimal information.
    It is currently identical and retained as an extension point for future changes.
    """
    pass


# ───────────────────────────────────────────────────────────────────────
# UPLOAD FILES (BOT → API)
# ───────────────────────────────────────────────────────────────────────

class UploadFilesResponseSchema(SchemaBase):
    urls: List[str]


# ───────────────────────────────────────────────────────────────────────
# DELETE FILES (admin → API)
# ───────────────────────────────────────────────────────────────────────
class DeleteFilesRequestSchema(SchemaBase):
    urls: List[HttpUrl]


class DeleteFilesResponseSchema(SchemaBase):
    status: str
    deleted: int

class ReplaceFileResponseSchema(SchemaBase):
    status: str
    old_url: str
    new_url: str
    field_name: str
    index: int | None = None

__all__ = [
    "ApplicationFileCreate",
    "ApplicationFileUpdate",
    "ApplicationFileOut",
    "ApplicationFileDashboard",
    "ApplicationFileUpdate",
    "ApplicationFileOut",
    "DeleteFilesResponseSchema",
    "DeleteFilesRequestSchema",
    "UploadFilesResponseSchema",
    "ReplaceFileResponseSchema",
]