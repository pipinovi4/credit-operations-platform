"""
Credit Operations Platform — Telegram bot bootstrap.
"""

from __future__ import annotations

import asyncio
import logging
import tracemalloc
import traceback
import warnings

from telegram.error import BadRequest, Forbidden, NetworkError, RetryAfter, TelegramError, TimedOut
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    MessageHandler,
    filters,
)
from contextlib import suppress

from core.db import create_db_pool
from rabbitmq.consumer import TelegramNotificationConsumer

from core.logger import log, setup_logging as core_setup_logging
from core.settings import load_settings

# Handlers
from handlers.application.router_selector import get_router
from helpers.ui_recovery import cleanup_stale_ui_from_context
from services.application_flow.application_session_state import ApplicationSessionState
from handlers.menu import on_callback
from handlers.start import cmd_start
from jobs import cleanup_user_data
from locales import load_all_locales


# ============================================================
# 🔧 Debug / logging bootstrap
# ============================================================
def configure_debug_logging() -> None:
    """
    Production-safe verbose logging for Telegram bot debugging.
    Keeps your core logger setup and additionally increases verbosity
    for PTB/httpx/asyncio.
    """
    core_setup_logging()

    root_logger = logging.getLogger()
    if root_logger.level > logging.DEBUG:
        root_logger.setLevel(logging.DEBUG)

    for name in (
        "telegram",
        "telegram.ext",
        "httpx",
        "httpcore",
        "asyncio",
    ):
        logging.getLogger(name).setLevel(logging.DEBUG)

    warnings.simplefilter("default", RuntimeWarning)
    tracemalloc.start(25)

    try:
        loop = asyncio.get_event_loop()
        loop.set_debug(True)
    except RuntimeError:
        pass


# ============================================================
# 🔥 Global error handler
# ============================================================
async def error_handler(update, context) -> None:
    error = context.error

    if update:
        if getattr(update, "message", None):
            user_id = getattr(update.message.from_user, "id", "unknown")
            origin = f"message from user {user_id}"
        elif getattr(update, "callback_query", None):
            user_id = getattr(update.callback_query.from_user, "id", "unknown")
            cb_data = update.callback_query.data
            origin = f"callback '{cb_data}' from user {user_id}"
        else:
            origin = f"unknown update type ({type(update).__name__})"
    else:
        origin = "update = None"

    log.error("[ERROR_HANDLER] origin=%s error_type=%s", origin, type(error).__name__)

    if update:
        try:
            log.debug("[ERROR_HANDLER] update_repr=%r", update)
        except Exception:
            log.debug("[ERROR_HANDLER] failed to repr(update)")

    if context:
        try:
            user_data_keys = list(getattr(context, "user_data", {}).keys())
            chat_data_keys = list(getattr(context, "chat_data", {}).keys())
            log.debug("[ERROR_HANDLER] user_data_keys=%s", user_data_keys)
            log.debug("[ERROR_HANDLER] chat_data_keys=%s", chat_data_keys)
        except Exception:
            log.debug("[ERROR_HANDLER] failed to inspect context data")

    formatted_tb = "".join(
        traceback.format_exception(type(error), error, error.__traceback__)
    )

    try:
        raise error
    except (BadRequest, Forbidden, RetryAfter, TimedOut, NetworkError):
        log.warning("[TG Warning] (%s) → %s", origin, error)
        log.warning("[TG Warning][TRACEBACK]\n%s", formatted_tb)
    except TelegramError:
        log.error("[TelegramError] (%s) → %s", origin, error)
        log.error("[TelegramError][TRACEBACK]\n%s", formatted_tb)
    except Exception:
        log.error("[Unhandled Exception] (%s)", origin)
        log.error("[Unhandled Exception][TRACEBACK]\n%s", formatted_tb)


# ============================================================
# 🔧 Unified message dispatcher
# ============================================================
async def handle_user_message(update, context):
    """
    Universal router for all user messages (text/file/contact/photo).
    Uses 3-mode router system:
    - ProgressRouter
    - EditRouter
    - ReviewRouter
    """
    msg = update.message
    if not msg:
        log.debug("[MSG ROUTER] update has no message, skipping")
        return None

    session = ApplicationSessionState(debug=True)
    await session.restore_or_start(update, context)

    await cleanup_stale_ui_from_context(context, update.effective_chat)

    router = get_router(update, context)
    if not router:
        log.debug("[MSG ROUTER] No router resolved")
        return None


    try:
        panel_mode = context.user_data.get("panel_mode")
        wizard = context.user_data.get("wizard")
        log.debug(
            "[MSG ROUTER] panel_mode=%s wizard_exists=%s wizard_type=%s",
            panel_mode,
            wizard is not None,
            type(wizard).__name__ if wizard is not None else None,
        )
    except Exception:
        log.debug("[MSG ROUTER] failed to inspect context.user_data")

    if msg.document or msg.photo:
        log.debug("[MSG ROUTER] dispatch -> on_file()")
        return await router.on_file()

    log.debug("[MSG ROUTER] dispatch -> on_text()")
    return await router.on_text()

async def on_post_init(app: Application) -> None:
    settings = load_settings()

    db_pool = await create_db_pool()

    consumer = TelegramNotificationConsumer(
        bot=app.bot,
        rabbitmq_url=settings.RABBITMQ_URL,
        db_pool=db_pool,
    )

    consumer_task = asyncio.create_task(consumer.start())

    app.bot_data["db_pool"] = db_pool
    app.bot_data["rabbitmq_consumer"] = consumer
    app.bot_data["rabbitmq_consumer_task"] = consumer_task

    log.info("[BOOT] RabbitMQ consumer started")


async def on_post_shutdown(app: Application) -> None:
    consumer_task = app.bot_data.get("rabbitmq_consumer_task")
    consumer = app.bot_data.get("rabbitmq_consumer")
    db_pool = app.bot_data.get("db_pool")

    if consumer_task:
        consumer_task.cancel()
        with suppress(asyncio.CancelledError):
            await consumer_task

    if consumer:
        await consumer.stop()

    if db_pool:
        await db_pool.close()

    log.info("[BOOT] RabbitMQ consumer stopped")

# ============================================================
# 🔧 Build Application
# ============================================================
def build_app() -> Application:
    settings = load_settings()

    app = (
        Application.builder()
        .token(settings.bot_token)
        .post_init(on_post_init)
        .post_shutdown(on_post_shutdown)
        .build()
    )

    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CallbackQueryHandler(on_callback))
    app.add_handler(
        MessageHandler(
            filters.ALL & ~filters.COMMAND,
            handle_user_message,
        )
    )

    app.add_error_handler(error_handler)

    if app.job_queue:
        app.job_queue.run_repeating(cleanup_user_data, interval=1800)
        log.debug("[BOOT] cleanup_user_data job registered interval=1800")
    else:
        log.warning("[BOOT] Job queue is not available")

    load_all_locales()
    log.debug("[BOOT] Locales loaded")

    return app


# ============================================================
# 🚀 Entrypoint
# ============================================================
def main() -> None:
    configure_debug_logging()
    log.info("Bootstrapping Credit Operations Platform bot...")

    app = build_app()

    log.info("🚀 Bot started (polling mode)")

    app.run_polling(
        allowed_updates=["message", "callback_query"],
        drop_pending_updates=False,
    )


if __name__ == "__main__":
    main()