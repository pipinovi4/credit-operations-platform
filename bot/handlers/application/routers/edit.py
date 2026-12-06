from __future__ import annotations

from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from telegram.error import BadRequest, Forbidden, TimedOut, RetryAfter, NetworkError
from copy import deepcopy

from constants.callbacks import CB_SAVE, CB_GOTO, CB_CANCEL
from handlers.application.routers.base import BaseRouter
from handlers.application.utils import resolve_canonical
from helpers.persist_helper import persist_session
from services.application_flow.application_session_state import ApplicationSessionState
from ui.panel.utils import resolve_label
from locales import translate as t, L10N

from handlers.application.prompt import (
    send_step_prompt,
    wipe_last_prompt,
    wipe_all_prompts,
)

SAFE_EX = (BadRequest, Forbidden, TimedOut, RetryAfter, NetworkError)


class EditRouter(BaseRouter):

    # ============================================================
    # UPDATE PANEL + SEND PROMPT
    # ============================================================
    async def update_panel(self):
        wizard = self.engine

        if not self.context.user_data.get("edit_intro_shown"):
            self.context.user_data["edit_selected_step_index"] = None

            intro = t(self.lang, "bodies.edit_mode_intro")
            msg = await self.msg.chat.send_message(intro)
            self.context.user_data["edit_intro_shown"] = True
            self.context.user_data["edit_intro_msg_id"] = msg.message_id

        await wipe_all_prompts(self.msg.chat, self.context)
        await self._safe_delete(self.msg)

        from ui.panel.edit import EditPanel

        panel = EditPanel(self.context, self.engine)
        await panel.upsert(self.msg)

        selected_index = self.context.user_data.get("edit_selected_step_index")
        if selected_index is not None:
            step = wizard.current_step()
            if step:
                await send_step_prompt(
                    msg=self.msg,
                    context=self.context,
                    lang=self.lang,
                    country=self.country,
                    step_key=step.key,
                )

        await persist_session(self.update, self.context)

    # ============================================================
    # UNIVERSAL DELETE
    # ============================================================
    async def _delete_msg_id(self, msg_id: int | None):
        if not msg_id:
            return
        try:
            await self.msg.chat.delete_message(msg_id)
        except SAFE_EX:
            pass

    # ============================================================
    # TEMP CLEANUP (errors, progress, selector)
    # ============================================================
    async def _cleanup_temp(self):
        keys = [
            "edit_error_msg",
            "edit_file_msg",
            "last_error_msg",
            "file_progress_msg",
            "enum_error_msg",
            "progress_error_msg",
            "selector_msg_id",
        ]
        for key in keys:
            msg_obj = self.context.user_data.pop(key, None)
            await self._delete_msg_id(msg_obj)

    # ============================================================
    # NOTIFICATION CLEANER
    # ============================================================
    async def _clear_notifications(self):
        keys = [
            "edit_intro_msg_id",
            "edit_select_msg_id",
            "edit_updated_msg_id",
        ]
        for key in keys:
            msg_id = self.context.user_data.pop(key, None)
            if msg_id:
                try:
                    await self.msg.chat.delete_message(msg_id)
                except SAFE_EX:
                    pass

    # ============================================================
    # TEXT INPUT
    # ============================================================
    async def on_text(self):
        wizard = self.engine

        if wizard.queue.index is None:
            await self._delete_msg_id(
                self.context.user_data.pop("edit_error_msg", None)
            )
            await self._delete_msg_id(
                self.context.user_data.pop("edit_select_msg_id", None)
            )
            await self._delete_msg_id(
                self.context.user_data.pop("edit_updated_msg_id", None)
            )
            await self._delete_msg_id(
                self.context.user_data.pop("selector_msg_id", None)
            )
            return await self._show_error(t(self.lang, "bodies.edit_no_field_selected"))

        step = wizard.current_step()
        key = step.key

        value = self._resolve_input_value(key)

        valid, canonical, display = await wizard.validate_input(key, value["canonical"])
        if not valid:
            return await self._show_error(display)

        if canonical is not None:
            value["canonical"] = canonical
        if display:
            value["display"] = display

        ok, error = wizard.process_answer(key, value["canonical"], value["display"])
        if not ok:
            return await self._show_error(error)

        session = ApplicationSessionState()
        await session.persist(self.update, self.context)

        label = resolve_label(self.lang, self.country, key)

        self.context.user_data["edit_selected_step_index"] = None
        self.context.user_data.pop("edit_intro_shown", None)

        await self._delete_msg_id(self.context.user_data.pop("edit_error_msg", None))
        await self._delete_msg_id(
            self.context.user_data.pop("edit_select_msg_id", None)
        )
        await self._delete_msg_id(
            self.context.user_data.pop("edit_updated_msg_id", None)
        )
        await self._delete_msg_id(self.context.user_data.pop("selector_msg_id", None))

        await self.update_panel()
        await self._notify_field_updated(label)
        return None    # ============================================================
    # FILE INPUT
    # ============================================================
    async def on_file(self):
        msg = self.msg
        ctx = self.context
        wizard = self.engine

        # 🛑 If no field is selected
        if wizard.queue.index is None:
            await self._delete_msg_id(self.context.user_data.pop("edit_error_msg", None))
            await self._delete_msg_id(self.context.user_data.pop("edit_select_msg_id", None))
            await self._delete_msg_id(self.context.user_data.pop("edit_updated_msg_id", None))
            await self._delete_msg_id(self.context.user_data.pop("selector_msg_id", None))
            return await self._show_error(
                t(self.lang, "bodies.edit_no_field_selected")
            )

        step = wizard.current_step()
        key = step.key
        cfg = self._get_step_cfg(key)
        max_files = cfg.get("max_files")

        # reject non-files
        if msg.text:
            return await self._show_error("📎 Attach a file instead of text.")
        if msg.contact:
            return await self._show_error("📎 Only documents or photos are accepted here.")

        # extract file
        if msg.document:
            file_item = {
                "file_id": msg.document.file_id,
                "mime": msg.document.mime_type or "",
                "size": msg.document.file_size or 0,
                "name": msg.document.file_name or "Document",
            }
        elif msg.photo:
            p = msg.photo[-1]
            file_item = {
                "file_id": p.file_id,
                "mime": "image/jpeg",
                "size": p.file_size or 0,
                "name": "Photo",
            }
        else:
            return await self._show_error("📎 Attach a document.")

        files_key = f"edit_files_{key}"
        stored = ctx.user_data.get(files_key)
        if not isinstance(stored, list):
            stored = []
            ctx.user_data[files_key] = stored

        stored.append(file_item)

        # incomplete?
        if max_files and len(stored) < max_files:
            try:
                await msg.delete()
            except SAFE_EX:
                pass

            prev = ctx.user_data.pop("file_progress_msg", None)
            await self._delete_msg_id(prev)

            progress = await self.msg.chat.send_message(
                f"File accepted ({len(stored)}/{max_files}). Attach the next file."
            )
            ctx.user_data["file_progress_msg"] = progress.message_id
            return None

        # enough → validate
        prev = ctx.user_data.pop("file_progress_msg", None)
        await self._delete_msg_id(prev)

        raw = stored
        ctx.user_data[files_key] = None

        valid, canonical, display = await wizard.validate_input(key, raw)
        if not valid:
            return await self._show_error(display)

        wizard.queue.answers[key] = {
            "canonical": canonical,
            "display": display,
        }

        session = ApplicationSessionState()
        await session.persist(self.update, self.context)

        label = resolve_label(self.lang, self.country, key)

        wizard.queue.index = None
        self.context.user_data.pop("edit_intro_shown", None)

        # 🧹 DELETE incomplete-warning if exists or prompts
        await self._delete_msg_id(self.context.user_data.pop("edit_error_msg", None))
        await self._delete_msg_id(self.context.user_data.pop("edit_select_msg_id", None))
        await self._delete_msg_id(self.context.user_data.pop("edit_updated_msg_id", None))
        await self._delete_msg_id(self.context.user_data.pop("selector_msg_id", None))

        # update + prompt
        await self.update_panel()

        # notify
        await self._notify_field_updated(label)

        return None

    # ============================================================
    # CALLBACKS
    # ============================================================
    async def on_callback(self, data: str):
        wizard = self.engine

        # RETURN → back to review
        if data == CB_SAVE:
            # check incomplete fields
            empty = await self._check_unfilled_fields()

            if empty:
                # prevent returning
                await self._clear_notifications()
                await wipe_last_prompt(self.msg.chat, self.context)

                # localized title
                warn = t(self.lang, "bodies.edit_incomplete_warning")

                # build the button list
                rows = []
                for key in empty:
                    label = resolve_label(self.lang, self.country, key)
                    step_index = next(i for i, s in enumerate(self.engine.queue.steps) if s.key == key)

                    rows.append([
                        InlineKeyboardButton(
                            f"⚠️ {label}",
                            callback_data=f"{CB_GOTO}{step_index}"
                        )
                    ])

                kb = InlineKeyboardMarkup(rows)

                msg = await self.msg.chat.send_message(
                    warn, reply_markup=kb, parse_mode="HTML"
                )
                self.context.user_data["edit_error_msg"] = msg.message_id
                return None

            # when all fields are complete, switch to Review
            await self._clear_notifications()
            await wipe_all_prompts(self.msg.chat, self.context)

            session = ApplicationSessionState()
            await session.set_panel_mode(self.update, self.context, "review")

            self.reset_snapshot()

            from handlers.application.router_selector import get_router
            return await get_router(self.update, self.context).update_panel()

        # ============================================================
        # CANCEL → return to the main menu
        # ============================================================
        if data == CB_CANCEL:
            chat = self.msg.chat
            ud = self.context.user_data

            # Delete all prompts
            try:
                await wipe_all_prompts(chat, self.context)
            except:
                pass

            # Delete all EditMode messages
            for key in [
                "edit_intro_msg_id",
                "edit_select_msg_id",
                "edit_updated_msg_id",
                "edit_error_msg",
                "selector_msg_id",
                "file_progress_msg",
                "progress_error_msg",
                "enum_error_msg",
            ]:
                msg_id = ud.pop(key, None)
                if msg_id:
                    try:
                        await chat.delete_message(msg_id)
                    except:
                        pass

            # Delete the Edit panel
            panel_id = ud.pop("panel_id", None)
            if panel_id:
                try:
                    await chat.delete_message(panel_id)
                except:
                    pass

            # Restore previous answers (rollback)
            self.restore_snapshot()
            self.reset_snapshot()

            # Clear the intro flag
            ud.pop("edit_intro_shown", None)

            # Return to REVIEW
            ud["panel_mode"] = "review"

            from handlers.application.router_selector import get_router
            return await get_router(self.update, self.context).update_panel()

        # choose field
        if data.startswith(CB_GOTO):
            arg = data[len(CB_GOTO):]

            if arg == "menu":
                return await self._show_field_selector()

            try:
                index = int(arg)
            except:
                return None

            sel = self.context.user_data.pop("selector_msg_id", None)
            await self._delete_msg_id(sel)

            if 0 <= index < len(wizard.queue.steps):
                self.context.user_data["edit_selected_step_index"] = index
                self.context.user_data["edit_selected_step_index"] = index
                wizard.queue.index = index
                label = resolve_label(self.lang, self.country, wizard.queue.steps[index].key)

                # notify selected
                await self._notify_field_selected(label)

                # update + prompt
                await self.update_panel()
            return None

        return None

    # ============================================================
    # FIELD SELECTOR POPUP
    # ============================================================
    async def _show_field_selector(self):
        steps = self.engine.queue.steps
        rows = []
        for i, step in enumerate(steps):
            label = resolve_label(self.lang, self.country, step.key)
            rows.append(
                [
                    InlineKeyboardButton(
                        f"{i + 1}. {label}", callback_data=f"{CB_GOTO}{i}"
                    )
                ]
            )

        kb = InlineKeyboardMarkup(rows)
        popup = await self.msg.chat.send_message(
            t(self.lang, "titles.select_field_title"),
            reply_markup=kb,
            parse_mode="HTML",
        )

        self.context.user_data["selector_msg_id"] = popup.message_id

    # ============================================================
    # ERROR
    # ============================================================
    async def _show_error(self, text: str):
        await self._cleanup_temp()
        return await self._show_router_error(
            text,
            error_key="edit_error_msg",
            resend_prompt=True,
            wipe_prompt=True,
            refresh_panel=True,
        )

    # ============================================================
    # NOTIFICATIONS
    # ============================================================
    async def _notify_field_selected(self, label: str):
        await self._clear_notifications()
        msg = await self.msg.chat.send_message(
            t(self.lang, "bodies.field_selected", label=label)
        )
        self.context.user_data["edit_select_msg_id"] = msg.message_id

    async def _notify_field_updated(self, label: str):
        await self._clear_notifications()
        msg = await self.msg.chat.send_message(
            t(self.lang, "bodies.field_updated", label=label)
        )
        self.context.user_data["edit_updated_msg_id"] = msg.message_id
        self.context.user_data["ui_state"]["prompt_ids"].append(msg.message_id)

    async def _check_unfilled_fields(self):
        wizard = self.engine
        steps = wizard.queue.steps
        answers = wizard.queue.answers

        empty = []
        for s in steps:
            key = s.key
            entry = answers.get(key)
            display = entry.get("display") if entry else None
            if not display:
                empty.append(key)

        return empty

__all__ = ["EditRouter"]
