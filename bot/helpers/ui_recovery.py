# helpers/ui_recovery.py
from __future__ import annotations

from telegram.error import BadRequest, Forbidden, TimedOut, RetryAfter, NetworkError

SAFE_EX = (BadRequest, Forbidden, TimedOut, RetryAfter, NetworkError)


async def delete_message_id_safe(chat, message_id: int | None) -> None:
    if not isinstance(message_id, int):
        return
    try:
        await chat.delete_message(message_id)
    except SAFE_EX:
        pass
    except Exception:
        pass


async def cleanup_stale_ui_from_context(context, chat) -> None:
    user_data = getattr(context, "user_data", {}) or {}

    single_id_keys = [
        "panel_id",
        "last_prompt_msg_id",
        "last_error_msg",
        "file_progress_msg",
        "progress_error_msg",
        "enum_error_msg",
        "edit_intro_msg_id",
        "edit_select_msg_id",
        "edit_updated_msg_id",
        "edit_error_msg",
        "edit_file_msg",
        "selector_msg_id",
        "offer_pdf_msg_id",
        "offer_confirm_msg_id",
        "pending_submit"
    ]

    for key in single_id_keys:
        msg_id = user_data.pop(key, None)
        await delete_message_id_safe(chat, msg_id)

    panel_ids = user_data.pop("panel_ids", None)
    if isinstance(panel_ids, list):
        for msg_id in panel_ids:
            await delete_message_id_safe(chat, msg_id)