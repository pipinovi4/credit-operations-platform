# handlers/menu.py

from __future__ import annotations

import os

from telegram import Update, InputMediaPhoto
from telegram.ext import ContextTypes

from constants.callbacks import (
    CB_COUNTRY_BACK,
    CB_BACK,
    CB_NEXT,
    CB_CANCEL,
    CB_EDIT,
    CB_SUBMIT,
    CB_SAVE,
    CB_OFFER_ACCEPT,
    CB_OFFER_BACK,
)

from core.logger import log
from handlers.my_applications import show_my_applications
from helpers.persist_helper import persist_session
from helpers.ui_recovery import cleanup_stale_ui_from_context
from locales import translate as t, WELCOME_TEXT
from handlers.application.prompt import send_step_prompt
from keyboards import kb_regions, kb_countries, kb_main_menu, kb_about, kb_support
from services.application_flow.application_session_state import ApplicationSessionState
from services.telegram_storage import (
    resolve_locale_with_fallback,
    upsert_telegram_user,
)

from ui import safe_edit, replace_with_text, reset_ui

# NEW — routers
from handlers.application.router_selector import get_router

from constants import (
    CB_REGION,
    CB_COUNTRY,
    CB_MENU,
    LANG_BY_COUNTRY,
    COUNTRY_TITLE,
    ABOUT_PHOTO_MSG_ID,
    ABOUT_TEXT_MSG_ID,
    CB_GOTO,
)

from locales import (
    BTN_APPLY,
    BTN_SUPPORT,
    BTN_ABOUT,
    BTN_CHANGE_COUNTRY,
    BTN_MY_APPS,
    BTN_BACK,
)


# ============================================================
# Cleanup helper for ABOUT section
# ============================================================
async def cleanup_about(chat, context: ContextTypes.DEFAULT_TYPE):
    photo_id = context.user_data.pop(ABOUT_PHOTO_MSG_ID, None)
    text_id = context.user_data.pop(ABOUT_TEXT_MSG_ID, None)

    for msg_id in (photo_id, text_id):
        if not msg_id:
            continue
        try:
            await chat.delete_message(msg_id)
        except Exception:
            pass


# ============================================================
# MAIN INLINE CALLBACK ROUTER
# ============================================================
async def on_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()

    data = q.data or ""
    lang, country = await resolve_locale_with_fallback(update, context)

    wizard = context.user_data.get("wizard")

    log.warning(f"[CALLBACK] data={data!r}")
    log.warning(f"[CALLBACK] wizard_exists={wizard is not None}")
    log.warning(
        f"[CALLBACK] callbacks="
        f"{[CB_CANCEL, CB_BACK, CB_NEXT, CB_EDIT, CB_SUBMIT, CB_SAVE, CB_OFFER_ACCEPT, CB_OFFER_BACK]}"
    )

    # ---------------------------------------------------------
    # PANEL ROUTING (progress/review/edit)
    # ---------------------------------------------------------
    WIZARD_CALLBACKS = {
        CB_CANCEL,
        CB_BACK,
        CB_NEXT,
        CB_EDIT,
        CB_SUBMIT,
        CB_SAVE,
        CB_OFFER_ACCEPT,
        CB_OFFER_BACK,
    }

    is_wizard_callback = data.startswith(CB_GOTO) or data in WIZARD_CALLBACKS

    if is_wizard_callback and not wizard:
        log.warning(f"[CALLBACK] wizard missing, attempting restore for data={data!r}")
        session = ApplicationSessionState(debug=True)
        try:
            wizard = await session.restore_or_start(update, context)
        except Exception:
            log.exception(f"[CALLBACK] Failed to restore wizard for data={data!r}")
            return None

    if data.startswith(CB_GOTO) and wizard:
        router = get_router(update, context)
        log.warning(f"[CALLBACK] panel_mode={context.user_data.get('panel_mode')!r}")
        log.warning(f"[CALLBACK] router={router.__class__.__name__}")
        return await router.on_callback(data)

    if wizard and data in WIZARD_CALLBACKS:
        log.warning(f"[CALLBACK] panel_mode={context.user_data.get('panel_mode')!r}")
        router = get_router(update, context)
        log.warning(f"[CALLBACK] router={router.__class__.__name__}")
        return await router.on_callback(data)

    # ---------------------------------------------------------
    # REGION SELECTED
    # ---------------------------------------------------------
    if data.startswith(CB_REGION):
        region_code = data.split(":", 1)[1]
        context.user_data["region"] = region_code

        # if no country selected yet
        if "country" not in context.user_data:
            return await safe_edit(
                q,
                WELCOME_TEXT,
                reply_markup=kb_countries(region_code),
                parse_mode="HTML",
            )

        return await safe_edit(
            q,
            t(lang, "bodies.back_to_region"),
            reply_markup=kb_countries(region_code, lang),
            parse_mode="HTML",
        )

    # ---------------------------------------------------------
    # COUNTRY SELECTED
    # ---------------------------------------------------------
    if data.startswith(CB_COUNTRY):
        country_code = data.split(":", 1)[1]
        context.user_data["country"] = country_code

        lang = LANG_BY_COUNTRY.get(country_code, "en")
        context.user_data["lang"] = lang

        text = (
            t(
                lang,
                "bodies.after_country_selected",
                country=COUNTRY_TITLE.get(country_code, country_code),
            )
            + "\n\n"
            + t(lang, "titles.menu_title")
        )

        try:
            await upsert_telegram_user(update, update.effective_chat.id, lang, country_code)
            return await safe_edit(
                q,
                text,
                reply_markup=kb_main_menu(lang),
                parse_mode="HTML",
            )
        except Exception as e:
            log.warning(f"[LANG_SYNC] Failed to sync telegram user language: {e}")

    if data == CB_COUNTRY_BACK:
        if "country" not in context.user_data:
            return await safe_edit(
                q, WELCOME_TEXT, reply_markup=kb_regions(), parse_mode="HTML"
            )

        return await safe_edit(
            q,
            t(lang, "bodies.back_to_region"),
            reply_markup=kb_regions(lang),
            parse_mode="HTML",
        )

    # ---------------------------------------------------------
    # MENU ACTIONS
    # ---------------------------------------------------------
    if not data.startswith(CB_MENU):
        return None

    action = data.split(":", 1)[1]

    # ---------------------------------------------------------------
    # APPLY — start wizard
    # ---------------------------------------------------------------
    if action == BTN_APPLY:
        await reset_ui(q, context)

        lang, country = await resolve_locale_with_fallback(update, context)

        session = ApplicationSessionState(debug=True)
        engine = await session.restore_or_start(update, context)

        await cleanup_stale_ui_from_context(context, update.effective_chat)

        router = get_router(update, context)
        await router.update_panel()

        panel_mode = context.user_data.get("panel_mode", "progress")

        if panel_mode == "progress":
            step = engine.current_step()
            if step:
                await send_step_prompt(
                    update.callback_query.message,
                    context,
                    lang,
                    country,
                    step.key,
                )
        elif panel_mode == "edit":
            selected_index = context.user_data.get("edit_selected_step_index")
            if selected_index is not None:
                step = engine.current_step()
                if step:
                    await send_step_prompt(
                        update.callback_query.message,
                        context,
                        lang,
                        country,
                        step.key,
                    )

        return await persist_session(update, context)

    # ---------------------------------------------------------------
    # SUPPORT
    # ---------------------------------------------------------------
    if action == BTN_SUPPORT:
        await cleanup_about(q.message.chat, context)

        support_username = os.getenv(
            "TELEGRAM_BOT_SUPPORT_USERNAME", "demo_support"
        )
        return await safe_edit(
            q,
            t(lang, "bodies.support_text", support_username=support_username),
            reply_markup=kb_support(lang),
            parse_mode="HTML",
        )

    # ---------------------------------------------------------------
    # ABOUT
    # ---------------------------------------------------------------
    if action == BTN_ABOUT:
        await cleanup_about(q.message.chat, context)

        file_id = os.getenv("ABOUT_FILE_ID")
        caption = t(lang, "bodies.about_full")

        if file_id:
            try:
                msg = await q.edit_message_media(
                    InputMediaPhoto(
                        media=file_id,
                        caption=caption,
                        parse_mode="HTML",
                    ),
                    reply_markup=kb_about(lang),
                )
                context.user_data[ABOUT_PHOTO_MSG_ID] = msg.message_id
                return None
            except Exception as e:
                log.warning(f"[ABOUT] Failed to replace media: {e}")

        # fallback text
        context.user_data[ABOUT_TEXT_MSG_ID] = q.message.message_id
        return await safe_edit(
            q,
            caption,
            reply_markup=kb_about(lang),
            parse_mode="HTML",
        )

    # ---------------------------------------------------------------
    # CHANGE COUNTRY
    # ---------------------------------------------------------------
    if action == BTN_CHANGE_COUNTRY:
        await cleanup_about(q.message.chat, context)

        return await safe_edit(
            q,
            t(lang, "bodies.back_to_region"),
            reply_markup=kb_regions(lang),
            parse_mode="HTML",
        )

    # ---------------------------------------------------------------
    # MY APPLICATIONS
    # ---------------------------------------------------------------
    if action == BTN_MY_APPS:
        return await show_my_applications(update, context)

    # ---------------------------------------------------------------
    # BACK
    # ---------------------------------------------------------------
    if action == BTN_BACK:
        return await replace_with_text(
            q,
            t(lang, "titles.menu_title"),
            reply_markup=kb_main_menu(lang),
            parse_mode="HTML"
        )

    return None


__all__ = ["on_callback", "cleanup_about"]
