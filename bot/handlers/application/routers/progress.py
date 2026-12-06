# handlers/application/routers/progress_router.py
from __future__ import annotations

from constants import CB_BACK, CB_NEXT, CB_CANCEL
from handlers.application import send_step_prompt, wipe_last_prompt
from handlers.application.prompt import wipe_all_prompts
from handlers.application.routers.base import BaseRouter
from locales import L10N
from helpers.persist_helper import persist_session
from services.application_flow.application_session_state import ApplicationSessionState


class ProgressRouter(BaseRouter):
    """
    Handles ONLY normal step filling mode.
    """

    async def update_panel(self):
        from ui.panel.progress import ProgressPanel

        panel = ProgressPanel(self.context, self.engine)
        await panel.upsert(self.msg)

        await persist_session(self.update, self.context)
    # ============================================================
    # FILE FLOW
    # ============================================================
    async def on_file(self):
        msg = self.msg
        context = self.context
        engine = self.engine
        lang = self.lang
        country = self.country

        step = engine.current_step()
        step_key = step.key

        locale = L10N.get(lang, {})
        step_cfg = locale.get("steps_by_country", {}).get(country, {}).get(
            step_key, {}
        ) or locale.get("steps", {}).get(step_key, {})

        max_files = step_cfg.get("max_files")

        if msg.text:
            return await self.error(step_key, "📎 Attach a file instead of text.")

        if msg.contact:
            return await self.error(
                step_key, "📎 This step accepts documents or photos only."
            )

        if msg.document:
            file_item = {
                "file_id": msg.document.file_id,
                "mime_type": msg.document.mime_type or "",
                "file_size": msg.document.file_size or 0,
                "name": msg.document.file_name or "Document",
            }
        elif msg.photo:
            p = msg.photo[-1]
            file_item = {
                "file_id": p.file_id,
                "mime_type": "image/jpeg",
                "file_size": p.file_size or 0,
                "name": "Photo",
            }
        else:
            return await self.error(step_key, "📎 Attach a document.")

        files_key = f"files_{step_key}"
        stored = context.user_data.get(files_key)

        if not isinstance(stored, list):
            stored = []
            context.user_data[files_key] = stored

        stored.append(file_item)

        if max_files and len(stored) < max_files:
            await self._safe_delete(msg)
            await self._set_file_progress(
                f"File accepted ({len(stored)}/{max_files}). Attach the next file."
            )
            return None

        await self._clear_file_progress()
        raw = stored
        context.user_data.pop(files_key, None)

        valid, canonical, display = await engine.validate_input(step_key, raw)
        if not valid:
            return await self.error(step_key, display)

        ok, _ = engine.process_answer(step_key, canonical, display)
        if not ok:
            return await self.error(step_key, "Could not process the response.")

        ok, next_step, _ = engine.next_step()
        if not ok:
            return await self.error(None, "Navigation error.")

        return await self.success(next_step)

    # ============================================================
    # TEXT FLOW
    # ============================================================
    async def on_text(self):
        engine = self.engine
        step = engine.current_step()
        step_key = step.key

        value = self._resolve_input_value(step_key)
        raw_for_validation = value["canonical"]

        valid, canonical, display = await engine.validate_input(
            step_key, raw_for_validation
        )
        if not valid:
            return await self.error(step_key, display)

        if canonical is not None:
            value["canonical"] = canonical
        if display:
            value["display"] = display

        ok, _ = engine.process_answer(step_key, value["canonical"], value["display"])
        if not ok:
            return await self.error(step_key, "Could not process the response.")

        ok, next_step, _ = engine.next_step()
        if not ok:
            return await self.error(None, "Navigation error.")

        return await self.success(next_step)

    # ============================================================
    # CALLBACKS (next/back/cancel)
    # ============================================================
    async def on_callback(self, data: str):
        engine = self.engine
        msg = self.msg
        lang = self.lang

        # -----------------------------
        # CANCEL → return to the main menu
        # -----------------------------
        if data == CB_CANCEL:
            chat = msg.chat
            ud = self.context.user_data

            # 1) Delete all prompts
            try:
                await wipe_all_prompts(chat, self.context)
            except:
                pass

            # 2) Delete file progress
            try:
                await self._clear_file_progress()
            except:
                pass

            # 3) Delete user messages
            try:
                if self.update.message:
                    await self.update.message.delete()
            except:
                pass

            # 4) Delete the panel (panel_id)
            panel_id = ud.pop("panel_id", None)
            if panel_id:
                try:
                    await chat.delete_message(panel_id)
                except:
                    pass

            # 5) Delete all Edit/Review messages
            for key in [
                "edit_intro_msg_id",
                "edit_select_msg_id",
                "edit_updated_msg_id",
                "selector_msg_id",
                "edit_error_msg",
                "progress_error_msg",
                "enum_error_msg",
                "file_progress_msg",
            ]:
                msg_id = ud.pop(key, None)
                if msg_id:
                    try:
                        await chat.delete_message(msg_id)
                    except:
                        pass

            # 6) Reset the wizard and all panel flags
            ud.pop("wizard", None)
            ud.pop("panel_mode", None)
            ud.pop("edit_intro_shown", None)

            # 7) Additional user_data cleanup (all files_*)
            keys_to_delete = [
                k
                for k in ud.keys()
                if k.startswith("files_") or k.startswith("edit_files_")
            ]
            for k in keys_to_delete:
                ud.pop(k, None)

            session = ApplicationSessionState()
            await session.clear(self.update, self.context, delete_remote=True)

            # 8) Return to the main menu
            from keyboards import kb_main_menu
            from locales import translate as t

            return await chat.send_message(
                t(lang, "titles.menu_title"),
                reply_markup=kb_main_menu(lang),
                parse_mode="HTML"
            )

        # -----------------------------
        # NEXT → next step
        # -----------------------------
        if data == CB_NEXT:
            self.context.user_data["panel_mode"] = "progress"
            success, next_step, _ = engine.next_step()
            if not success:
                return await self.error(None, "Navigation error.")
            await persist_session(self.update, self.context)
            return await self.success(next_step)

        # -----------------------------
        # BACK → previous step
        # -----------------------------
        if data == CB_BACK:
            self.context.user_data["panel_mode"] = "progress"
            ok, prev_step, _ = engine.prev_step()
            if not ok:
                return await self.error(None, "You are on the first step.")

            await self._clear_file_progress()
            await wipe_last_prompt(self.msg.chat, self.context)
            await self.update_panel()

            if prev_step:
                await send_step_prompt(
                    self.msg,
                    self.context,
                    self.lang,
                    self.country,
                    prev_step.key,
                )

            await persist_session(self.update, self.context)
            return None
        return None

    async def error(self, step_key: str | None, text: str):
        await self._clear_file_progress()
        return await self._show_router_error(
            text,
            error_key="progress_error_msg",
            resend_prompt=bool(step_key),
            wipe_prompt=True,
            refresh_panel=True,
        )


__all__ = [
    "ProgressRouter",
]