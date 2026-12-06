from __future__ import annotations

from handlers.application.routers.base import BaseRouter
from helpers.persist_helper import persist_session
from keyboards.offer import kb_offer_confirm
from services.application_flow.application_session_state import ApplicationSessionState
from services.telegram_storage import resolve_locale_with_fallback
from ui.panel.cleaner import CleanerPanel
from constants.callbacks import CB_EDIT, CB_CANCEL, CB_SUBMIT, CB_OFFER_ACCEPT
from services.application_flow.submit import ApplicationSubmitService
from services.build_offer_pdf_bytes import build_offer_pdf_bytes
from constants.callbacks import CB_OFFER_BACK
from handlers.application.prompt import wipe_all_prompts
from io import BytesIO


def build_application_payload(answers: dict, telegram_id: int, country: str):
    """
    Converts wizard.answers to backend JSON
    """
    fields = {}

    for key, val in answers.items():
        # For photos and documents
        if isinstance(val.get("canonical"), list):
            fields[key] = val["canonical"]  # file list
        else:
            fields[key] = val["canonical"]  # plain text or number

    return {"telegram_id": telegram_id, "country": country, "fields": fields}


class ReviewRouter(BaseRouter):
    """
    Router for REVIEW MODE:
    - Shows static summary of all fields
    - Handles: Edit / Cancel / Submit
    """

    async def update_panel(self):
        from ui.panel.review import ReviewPanel

        panel = ReviewPanel(self.context, self.engine)
        await panel.upsert(self.msg)

        await persist_session(self.update, self.context)


    async def on_text(self):
        return None

    async def on_file(self):
        return None

    # ---------------------------------------------------------
    # UNIVERSAL CLEANUP BEFORE EXIT
    # ---------------------------------------------------------
    async def _cleanup_wizard(self):
        chat = self.msg.chat

        # 1) remove all panel messages
        try:
            cleaner = CleanerPanel(self.context)
            await cleaner.wipe_all(chat)
        except:
            pass

        # 2) remove last prompt
        pid = self.context.user_data.pop("last_prompt_msg_id", None)
        if isinstance(pid, int):
            try:
                await chat.delete_message(pid)
            except:
                pass

        # 4) remove error messages
        err = self.context.user_data.pop("edit_error_msg", None)
        if isinstance(err, int):
            try:
                await chat.delete_message(err)
            except:
                pass

    # ---------------------------------------------------------
    # CALLBACK HANDLING
    # ---------------------------------------------------------
    async def on_callback(self, data: str):
        # -------- EDIT --------
        if data == CB_EDIT:
            await wipe_all_prompts(self.msg.chat, self.context)

            session = ApplicationSessionState()
            await session.set_panel_mode(self.update, self.context, "edit")
            self.take_snapshot()

            from handlers.application.router_selector import get_router
            await get_router(self.update, self.context).update_panel()
            return None


        # -------- CANCEL --------
        if data == CB_CANCEL:
            lang, _ = await resolve_locale_with_fallback(self.update, self.context)

            await self._cleanup_wizard()

            session = ApplicationSessionState()
            await session.clear(self.update, self.context, delete_remote=True)

            from keyboards import kb_main_menu
            from locales import translate as t

            return await self.msg.chat.send_message(
                t(lang, "titles.menu_title"),
                reply_markup=kb_main_menu(lang),
                parse_mode="HTML",
            )

        # -------- SUBMIT -> show the offer --------
        if data == CB_SUBMIT:
            lang, _ = await resolve_locale_with_fallback(self.update, self.context)

            if self.context.user_data.get("pending_submit"):
                return None
            self.context.user_data["pending_submit"] = True

            await self._cleanup_wizard()
            await wipe_all_prompts(chat=self.msg.chat, context=self.context)
            try:
                pdf_bytes = build_offer_pdf_bytes(version="DEMO-1.0")
                bio = BytesIO(pdf_bytes)
                bio.name = "Terms-DEMO-1.0.pdf"

                pdf_msg = await self.msg.chat.send_document(
                    document=bio,
                    caption="📄 Credit Operations Platform demo terms\nDocument version: DEMO-1.0",
                )
                self.context.user_data["offer_pdf_msg_id"] = pdf_msg.message_id
                self.context.user_data["pending_submit"] = False
            except Exception:
                pass

            confirm_msg = await self.msg.chat.send_message(
                "By selecting “Continue,” you confirm that you have read and accepted the Credit Operations Platform demo terms.",
                reply_markup=kb_offer_confirm(lang),
            )
            self.context.user_data["offer_confirm_msg_id"] = confirm_msg.message_id
            await persist_session(self.update, self.context)
            return None

        # -------- BACK (return from the offer to review) --------
        if data == CB_OFFER_BACK:
            self.context.user_data.pop("pending_submit", None)
            await self._cleanup_offer_messages()
            session = ApplicationSessionState()
            await session.set_panel_mode(self.update, self.context, "edit")
            await self.update_panel()
            return None

        if data == CB_OFFER_ACCEPT:
            return await self._submit_application()
        return None

    async def _cleanup_before_offer(self):
        chat = self.msg.chat

        try:
            cleaner = CleanerPanel(self.context)
            await cleaner.wipe_all(chat)
        except Exception:
            pass

        try:
            await wipe_all_prompts(chat, self.context)
        except Exception:
            pass

        pid = self.context.user_data.pop("last_prompt_msg_id", None)
        if isinstance(pid, int):
            try:
                await chat.delete_message(pid)
            except Exception:
                pass

    async def _cleanup_offer_messages(self):
        chat = self.msg.chat
        for key in ("offer_pdf_msg_id", "offer_confirm_msg_id"):
            mid = self.context.user_data.pop(key, None)
            if isinstance(mid, int):
                try:
                    await chat.delete_message(mid)
                except Exception:
                    pass

    async def _submit_application(self):
        lang, _ = await resolve_locale_with_fallback(self.update, self.context)

        if self.context.user_data.get("is_submitting"):
            return None
        self.context.user_data["is_submitting"] = True

        try:
            answers = self.engine.queue.answers
            telegram_id = self.update.effective_user.id

            service = ApplicationSubmitService(bot=self.context.bot)
            access_code = answers.get("access_code", {}).get("canonical")

            app_id, _patch = await service.submit(
                telegram_id=telegram_id,
                answers=answers,
                access_code=access_code,
            )

            self.context.user_data.pop("pending_submit", None)
            await self._cleanup_offer_messages()
            session = ApplicationSessionState()
            await session.clear(update=self.update, context=self.context, delete_remote=True)

            from keyboards import kb_applications
            from locales import translate as t

            return await self.msg.chat.send_message(
                t(lang, "bodies.my_apps_stub")
                + f"\n\nApplication ID: <code>{app_id}</code>\n"
                + t(lang, "titles.menu_title"),
                reply_markup=kb_applications(lang),
                parse_mode="HTML",
            )
        finally:
            self.context.user_data["is_submitting"] = False


__all__ = ["ReviewRouter"]
