from __future__ import annotations

from typing import Any


def build_queue_state(engine) -> dict[str, Any]:
    if not engine:
        return {}

    return {
        "inserted_by_parent": dict(getattr(engine.queue, "_inserted_by_parent", {})),
        "steps": [step.key for step in getattr(engine.queue, "steps", [])],
    }


def build_ui_state_from_context(context) -> dict[str, Any]:
    user_data = getattr(context, "user_data", {}) or {}

    ui_state: dict[str, Any] = {}

    panel_id = user_data.get("panel_id")
    if isinstance(panel_id, int):
        ui_state["panel_id"] = panel_id

    panel_ids = user_data.get("panel_ids")
    if isinstance(panel_ids, list):
        ui_state["panel_ids"] = [x for x in panel_ids if isinstance(x, int)]

    last_prompt_msg_id = user_data.get("last_prompt_msg_id")
    if isinstance(last_prompt_msg_id, int):
        ui_state["last_prompt_msg_id"] = last_prompt_msg_id

    prompt_ids = user_data.get("prompt_ids")
    if isinstance(prompt_ids, list):
        ui_state["prompt_ids"] = [x for x in prompt_ids if isinstance(x, int)]

    last_error_msg = user_data.get("last_error_msg")
    if isinstance(last_error_msg, int):
        ui_state["last_error_msg"] = last_error_msg

    file_progress_msg = user_data.get("file_progress_msg")
    if isinstance(file_progress_msg, int):
        ui_state["file_progress_msg"] = file_progress_msg

    progress_error_msg = user_data.get("progress_error_msg")
    if isinstance(progress_error_msg, int):
        ui_state["progress_error_msg"] = progress_error_msg

    enum_error_msg = user_data.get("enum_error_msg")
    if isinstance(enum_error_msg, int):
        ui_state["enum_error_msg"] = enum_error_msg

    edit_intro_shown = user_data.get("edit_intro_shown")
    if isinstance(edit_intro_shown, bool):
        ui_state["edit_intro_shown"] = edit_intro_shown

    for key in (
        "edit_intro_msg_id",
        "edit_select_msg_id",
        "edit_updated_msg_id",
        "edit_error_msg",
        "edit_file_msg",
        "selector_msg_id",
        "offer_pdf_msg_id",
        "offer_confirm_msg_id",
    ):
        value = user_data.get(key)
        if isinstance(value, int):
            ui_state[key] = value

    for key in ("pending_submit", "is_submitting"):
        value = user_data.get(key)
        if isinstance(value, bool):
            ui_state[key] = value

    region = user_data.get("region")
    if isinstance(region, str):
        ui_state["region"] = region

    sent_step_videos = user_data.get("sent_step_videos")
    if isinstance(sent_step_videos, dict):
        ui_state["sent_step_videos"] = sent_step_videos
    else:
        ui_state["sent_step_videos"] = {}

    wizard_snapshot = user_data.get("wizard_snapshot")
    if isinstance(wizard_snapshot, dict):
        ui_state["wizard_snapshot"] = wizard_snapshot

    files_state = {
        k: v
        for k, v in user_data.items()
        if (k.startswith("files_") or k.startswith("edit_files_"))
    }
    if files_state:
        ui_state["files_state"] = files_state

    return ui_state


def build_full_application_draft_payload_from_context(
    context,
    telegram_id: int,
) -> dict[str, Any]:
    user_data = getattr(context, "user_data", {}) or {}

    lang = user_data.get("lang", "en")
    country = user_data.get("country", "US")
    panel_mode = user_data.get("panel_mode", "progress")
    wizard = user_data.get("wizard")

    current_step = None
    current_index = 0
    data: dict[str, Any] = {}
    queue_state: dict[str, Any] = {}
    ui_state: dict[str, Any] = build_ui_state_from_context(context)

    if wizard:
        raw_index = getattr(getattr(wizard, "queue", None), "index", 0)
        if not isinstance(raw_index, int):
            raw_index = 0

        steps = getattr(getattr(wizard, "queue", None), "steps", []) or []

        if raw_index < 0:
            raw_index = 0
        if steps and raw_index >= len(steps):
            raw_index = max(0, len(steps) - 1)

        current_index = raw_index

        step = None
        if 0 <= current_index < len(steps):
            step = steps[current_index]

        current_step = step.key if step else None
        data = dict(getattr(getattr(wizard, "queue", None), "answers", {}) or {})
        queue_state = build_queue_state(wizard)

    return {
        "telegram_id": telegram_id,
        "lang": lang,
        "country": country,
        "panel_mode": panel_mode,
        "current_step": current_step,
        "current_index": current_index,
        "data": data,
        "queue_state": queue_state,
        "ui_state": ui_state,
    }


def build_draft_payload_from_context(context, telegram_id: int) -> dict[str, Any]:
    """
    Backward-compatible alias.
    Prefer build_full_application_draft_payload_from_context().
    """
    return build_full_application_draft_payload_from_context(context, telegram_id)


def hydrate_context_from_draft(context, draft: dict[str, Any]) -> None:
    user_data = getattr(context, "user_data", {})

    user_data["lang"] = draft.get("lang") or "en"
    user_data["country"] = draft.get("country") or "US"
    user_data["panel_mode"] = draft.get("panel_mode") or "progress"

    ui_state = draft.get("ui_state") or {}
    if not isinstance(ui_state, dict):
        ui_state = {}

    for key, value in ui_state.items():
        if key == "files_state" and isinstance(value, dict):
            for file_key, file_value in value.items():
                user_data[file_key] = file_value
            continue

        user_data[key] = value