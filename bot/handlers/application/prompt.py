from __future__ import annotations

from telegram import ReplyKeyboardRemove, ForceReply
from telegram.ext import ContextTypes

from ui.keyboard_builder import build_keyboard
from locales import L10N
from constants import LAST_PROMPT_MSG_ID

_SENT_VIDEOS_KEY = "sent_step_videos"


# =====================================================================
#   UNIVERSAL CLEANER FOR ALL PROMPTS
# =====================================================================
async def wipe_last_prompt(chat, context: ContextTypes.DEFAULT_TYPE):
    pid = context.user_data.pop(LAST_PROMPT_MSG_ID, None)
    if pid:
        try:
            await chat.delete_message(pid)
        except Exception:
            pass


async def wipe_all_prompts(chat, context: ContextTypes.DEFAULT_TYPE):
    """
    Clears ALL prompt messages tracked in prompt_ids[].
    This fixes the "old prompts remain forever" bug.
    """
    ids = context.user_data.pop("prompt_ids", [])
    for mid in ids:
        try:
            await chat.delete_message(mid)
        except Exception:
            pass

    # also remove last_prompt_id for safety
    pid = context.user_data.pop(LAST_PROMPT_MSG_ID, None)
    if pid:
        try:
            await chat.delete_message(pid)
        except Exception:
            pass


# =====================================================================
#   STEP CFG RESOLUTION (full dict, not only prompt)
# =====================================================================
def get_step_cfg(lang: str, country: str, step_key: str) -> dict | None:
    locale = L10N.get(lang, {})
    steps = locale.get("steps", {})
    steps_by_country = locale.get("steps_by_country", {})

    cfg = steps_by_country.get(country, {}).get(step_key)
    if isinstance(cfg, dict):
        return cfg

    cfg = steps.get(step_key)
    if isinstance(cfg, dict):
        return cfg

    return None


# =====================================================================
#   PROMPT TEXT RESOLUTION
# =====================================================================
def get_prompt(lang: str, country: str, step_key: str) -> str:
    cfg = get_step_cfg(lang, country, step_key)
    if cfg and "prompt" in cfg:
        return cfg["prompt"]
    return f"[{step_key}]"


async def _maybe_send_step_video(
    msg, context: ContextTypes.DEFAULT_TYPE, step_key: str, step_cfg: dict | None
):
    if not step_cfg:
        return
    video_id = step_cfg.get("video_file_id")
    if not video_id:
        return

    sent_steps = context.user_data.setdefault(_SENT_VIDEOS_KEY, [])
    if step_key in sent_steps:
        return

    try:
        video_msg = await msg.chat.send_video(video=video_id)

        arr = context.user_data.setdefault("prompt_ids", [])
        arr.append(video_msg.message_id)

        sent_steps.append(step_key)
        context.user_data["last_prompt_msg_id"] = video_msg.message_id
    except Exception:
        pass


# =====================================================================
#   MAIN PROMPT SENDER
# =====================================================================
async def send_step_prompt(
    msg,
    context: ContextTypes.DEFAULT_TYPE,
    lang: str,
    country: str,
    step_key: str,
    prefill: str | None = None,
):
    await wipe_all_prompts(msg.chat, context)

    step_cfg = get_step_cfg(lang, country, step_key)
    text = (step_cfg or {}).get("prompt") or f"[{step_key}]"

    await _maybe_send_step_video(msg, context, step_key, step_cfg)

    if prefill:
        composed = (
            f"{text}\n\n"
            f"✏️ <b>Edit the previous value:</b>\n"
            f"<code>{prefill}</code>"
        )
        sent = await msg.chat.send_message(
            text=composed,
            parse_mode="HTML",
            reply_markup=ForceReply(input_field_placeholder=prefill),
        )
        context.user_data[LAST_PROMPT_MSG_ID] = sent.message_id
        arr = context.user_data.setdefault("prompt_ids", [])
        arr.append(sent.message_id)
        return sent

    kb = build_keyboard(lang, country, step_key)

    try:
        sent = await msg.chat.send_message(
            text=text,
            parse_mode="HTML",
            reply_markup=kb,
        )
        context.user_data["last_prompt_msg_id"] = sent.message_id
    except Exception:
        sent = await msg.chat.send_message(
            text=text,
            parse_mode="HTML",
            reply_markup=ReplyKeyboardRemove(),
        )
        context.user_data["last_prompt_msg_id"] = sent.message_id

    context.user_data[LAST_PROMPT_MSG_ID] = sent.message_id
    arr = context.user_data.setdefault("prompt_ids", [])
    arr.append(sent.message_id)

    return sent

__all__ = [
    "send_step_prompt",
    "get_prompt",
    "get_step_cfg",
    "wipe_last_prompt",
    "wipe_all_prompts",
]