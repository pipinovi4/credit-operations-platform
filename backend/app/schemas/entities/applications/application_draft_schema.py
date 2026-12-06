from __future__ import annotations

from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import ConfigDict, Field

from app.schemas import SchemaBase


# =========================================================
# Nested JSON schemas
# =========================================================

class DraftAnswerValue(SchemaBase):
    canonical: Any = None
    display: Any = None

    model_config = ConfigDict(extra="allow")


class DraftQueueState(SchemaBase):
    inserted_by_parent: dict[str, list[str]] = Field(default_factory=dict)
    steps: list[str] = Field(default_factory=list)

    model_config = ConfigDict(extra="allow")


class DraftUIState(SchemaBase):
    panel_id: int | None = None
    panel_ids: list[int] = Field(default_factory=list)
    last_prompt_msg_id: int | None = None
    last_error_msg: int | None = None

    file_progress_msg: int | None = None
    progress_error_msg: int | None = None
    enum_error_msg: int | None = None

    edit_intro_shown: bool | None = None
    edit_intro_msg_id: int | None = None
    edit_select_msg_id: int | None = None
    edit_updated_msg_id: int | None = None
    edit_error_msg: int | None = None
    edit_file_msg: int | None = None
    selector_msg_id: int | None = None

    offer_pdf_msg_id: int | None = None
    offer_confirm_msg_id: int | None = None

    pending_submit: bool | None = None
    is_submitting: bool | None = None

    about_photo_msg_id: int | None = None
    about_text_msg_id: int | None = None

    region: str | None = None

    sent_step_videos: dict[str, Any] = Field(default_factory=dict)
    wizard_snapshot: dict[str, Any] = Field(default_factory=dict)
    files_state: dict[str, Any] = Field(default_factory=dict)
    
# =========================================================
# Shared fields
# =========================================================

class ApplicationDraftFields(SchemaBase):
    telegram_id: int
    lang: str = Field(default="en", max_length=8)
    country: str = Field(default="US", max_length=8)
    panel_mode: Literal["progress", "edit", "review"] = "progress"
    current_step: str | None = Field(default=None, max_length=128)
    current_index: int = 0

    data: dict[str, DraftAnswerValue] = Field(default_factory=dict)
    queue_state: DraftQueueState = Field(default_factory=DraftQueueState)
    ui_state: DraftUIState = Field(default_factory=DraftUIState)

    model_config = ConfigDict(extra="allow")


# =========================================================
# Create
# =========================================================

class ApplicationDraftCreate(ApplicationDraftFields):
    pass


# =========================================================
# Update / PATCH
# =========================================================

class ApplicationDraftUpdate(SchemaBase):
    lang: str | None = Field(default=None, max_length=8)
    country: str | None = Field(default=None, max_length=8)
    panel_mode: Literal["progress", "edit", "review"] | None = None
    current_step: str | None = Field(default=None, max_length=128)
    current_index: int | None = None

    data: dict[str, DraftAnswerValue] | None = None
    queue_state: DraftQueueState | None = None
    ui_state: DraftUIState | None = None

    model_config = ConfigDict(extra="allow")


# =========================================================
# Upsert by telegram_id
# =========================================================

class ApplicationDraftUpsert(ApplicationDraftFields):
    pass


# =========================================================
# Response schemas
# =========================================================

class ApplicationDraftOut(ApplicationDraftFields):
    id: UUID
    is_deleted: bool
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class ApplicationDraftShort(SchemaBase):
    id: UUID
    telegram_id: int
    panel_mode: Literal["progress", "edit", "review"]
    current_step: str | None = None
    current_index: int
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)