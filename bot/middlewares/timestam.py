from datetime import UTC, datetime
from telegram import Update
from telegram.ext import ContextTypes

async def stamp_user_context(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Middleware: each interaction updates _ts in user_data.
    Applies to:
    • message
    • callback_query
    • command
    """

    context.user_data["_ts"] = datetime.now(UTC)

__all__ = ["stamp_user_context"]