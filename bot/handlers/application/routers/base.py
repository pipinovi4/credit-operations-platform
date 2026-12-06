# handlers/application/routers/base.py
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional
import copy

from telegram import Update, Message
from telegram.ext import ContextTypes
from telegram.error import BadRequest, Forbidden, TimedOut, RetryAfter, NetworkError

from handlers.application import resolve_canonical
from handlers.application.prompt import send_step_prompt, wipe_last_prompt
from core.logger import log
from helpers.persist_helper import persist_session
from locales import L10N
from services.application_flow.application_session_state import ApplicationSessionState

SAFE_EX = (BadRequest, Forbidden, TimedOut, RetryAfter, NetworkError)


class BaseRouter(ABC):
    """
    Abstract base router for all 3 modes:
    - progress
    - edit
    - review

    Contains shared logic:
    ✔ delete helpers
    ✔ error handling
    ✔ success handling
    ✔ finishing wizard
    ✔ file-progress msg handling
    ✔ prompt helpers
    """

    def __init__(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        self.update = update
        self.context = context
        self.msg: Message = update.message or update.callback_query.message

        self.engine = context.user_data.get("wizard")
        self.lang = self.engine.lang if self.engine else "en"
        self.country = self.engine.country if self.engine else "US"

    # ============================================================
    # HELPERS
    # ============================================================
    @staticmethod
    async def _safe_delete(msg: Optional[Message]):
        """Safely delete any message."""
        if not msg:
            return
        try:
            await msg.delete()
        except SAFE_EX:
            pass
        except Exception:
            pass

    async def _delete_message_id(self, message_id: int | None):
        if not message_id:
            return
        try:
            await self.msg.chat.delete_message(message_id)
        except SAFE_EX:
            pass
        except Exception:
            pass

    async def _clear_file_progress(self):
        pending = self.context.user_data.get("file_progress_msg")
        if isinstance(pending, int):
            await self._delete_message_id(pending)
        self.context.user_data.pop("file_progress_msg", None)

    async def _set_file_progress(self, text: str):
        await self._clear_file_progress()
        new_msg = await self.msg.chat.send_message(text)
        self.context.user_data["file_progress_msg"] = new_msg.message_id
        await persist_session(self.update, self.context)

    # ============================================================
    # ERROR HANDLING
    # ============================================================
    async def error(self, step_key: str, display_text: str):
        await self._safe_delete(self.msg)

        prev = self.context.user_data.get("last_error_msg")
        if isinstance(prev, int):
            await self._delete_message_id(prev)

        await self.update_panel()

        err = await self.msg.chat.send_message(display_text)
        self.context.user_data["last_error_msg"] = err.message_id

        await self._clear_file_progress()

        await wipe_last_prompt(self.msg.chat, self.context)

        if step_key:
            await send_step_prompt(
                self.msg,
                self.context,
                self.lang,
                self.country,
                step_key,
            )

        await persist_session(self.update, self.context)
        return None

    # ============================================================
    # SUCCESS HANDLING
    # ============================================================
    async def success(self, next_step):
        await self._clear_file_progress()

        if self.update.message:
            await self._safe_delete(self.update.message)

        await wipe_last_prompt(self.msg.chat, self.context)

        if self.engine.is_finished():
            from handlers.application.finish import _finish_wizard

            log.info("[Router] Wizard finished 🎉")
            await _finish_wizard(self.update, self.context)
            await persist_session(self.update, self.context)
            return None

        await self.update_panel()

        if next_step:
            await send_step_prompt(
                self.msg,
                self.context,
                self.lang,
                self.country,
                next_step.key,
            )

        await persist_session(self.update, self.context)
        return None

    def _get_raw_input(self) -> str:
        if self.msg.contact and self.msg.contact.phone_number:
            return self.msg.contact.phone_number.strip()
        if self.msg.text:
            return self.msg.text.strip()
        return ""

    def _get_step_cfg(self, step_key: str) -> dict:
        locale = L10N.get(self.lang, {})
        return locale.get("steps_by_country", {}).get(self.country, {}).get(
            step_key, {}
        ) or locale.get("steps", {}).get(step_key, {})

    def _resolve_input_value(self, step_key: str) -> dict:
        raw = self._get_raw_input()
        cfg = self._get_step_cfg(step_key)
        return resolve_canonical(cfg, raw)

    async def _show_router_error(
        self,
        text: str,
        *,
        error_key: str,
        resend_prompt: bool = True,
        wipe_prompt: bool = True,
        refresh_panel: bool = True,
    ):
        if self._is_user_message(self.msg):
            try:
                await self.msg.delete()
            except SAFE_EXCEPTIONS:
                pass

        if wipe_prompt:
            await wipe_last_prompt(self.msg.chat, self.context)

        if refresh_panel:
            await self.update_panel()

        err = await self.msg.chat.send_message(text)
        self.context.user_data[error_key] = err.message_id

        if resend_prompt:
            step = self.engine.current_step()
            if step:
                await send_step_prompt(
                    msg=self.msg,
                    context=self.context,
                    lang=self.lang,
                    country=self.country,
                    step_key=step.key,
                )

        session = ApplicationSessionState()
        await session.persist(self.update, self.context)

    @staticmethod
    def _is_user_message(msg):
        return msg and msg.reply_markup is None

    # ============================================================
    # PANEL HANDLING FOR SUBCLASSES
    # ============================================================
    async def update_panel(self):
        """Routers override this to re-render their panel (Progress/Edit/Review)."""
        pass

    def take_snapshot(self):
        """Deep-clone SmartQueue to allow rollback during Edit."""
        if not self.engine:
            return

        q = self.engine.queue
        snapshot = {
            "steps": copy.deepcopy(q.steps),
            "index": q.index,
            "answers": copy.deepcopy(q.answers),
            "_inserted_by_parent": copy.deepcopy(q._inserted_by_parent),
        }

        self.context.user_data["wizard_snapshot"] = snapshot
        log.debug("[Router] Snapshot saved")

    def restore_snapshot(self):
        """Restore SmartQueue state from snapshot."""
        snapshot = self.context.user_data.get("wizard_snapshot")
        if not snapshot or not self.engine:
            log.warning("[Router] No snapshot to restore")
            return

        q = self.engine.queue
        q.steps = copy.deepcopy(snapshot["steps"])
        q.index = snapshot["index"]
        q.answers = copy.deepcopy(snapshot["answers"])
        q._inserted_by_parent = copy.deepcopy(snapshot["_inserted_by_parent"])

        log.debug("[Router] Snapshot restored")

    def reset_snapshot(self):
        """Erase saved snapshot after commit."""
        if "wizard_snapshot" in self.context.user_data:
            del self.context.user_data["wizard_snapshot"]
            log.debug("[Router] Snapshot cleared")

    # ============================================================
    # ABSTRACT API (each router implements its own logic)
    # ============================================================
    @abstractmethod
    async def on_text(self):
        pass

    @abstractmethod
    async def on_file(self):
        pass

    @abstractmethod
    async def on_callback(self, data: str):
        pass
