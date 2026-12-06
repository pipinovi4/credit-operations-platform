from telegram import Update
from telegram.ext import ContextTypes
from html import escape

from keyboards.applications import kb_applications
from repository.application import ApplicationRepository
from locales import translate as t
from services.telegram_storage import resolve_locale_with_fallback


def _format_apps_html(lang: str, apps: list[dict]) -> str:
    if not apps:
        return t(lang, "bodies.applications_empty")

    lines: list[str] = []
    lines.append(f"📄 <b>{escape(t(lang, 'titles.applications_title'))}</b> ({len(apps)})\n")

    for i, a in enumerate(apps, 1):
        data = a.get("data") or {}
        full_name = escape(str(data.get("full_name", "—")))
        phone = escape(str(data.get("phone", "—")))
        email = escape(str(data.get("email", "—")))
        app_id = escape(str(a.get("id", "—")))

        lines.append(
            f"<b>{i}) {full_name}</b>\n"
            f"📞 {phone}\n"
            f"✉️ {email}\n"
            f"🆔 <code>{app_id}</code>\n"
        )

    return "\n".join(lines)


async def show_my_applications(update: Update, context: ContextTypes.DEFAULT_TYPE):
    lang, _ = await resolve_locale_with_fallback(update, context)
    telegram_id = update.effective_user.id

    repo = ApplicationRepository()
    try:
        apps = await repo.fetch_my_applications(telegram_id, include_deleted=False)
        text = _format_apps_html(lang, apps)

        if update.callback_query:
            await update.callback_query.answer()
            await update.callback_query.edit_message_text(
                text=text,
                reply_markup=kb_applications(lang),
                parse_mode="HTML",
            )
        else:
            await update.effective_message.reply_text(
                text=text,
                reply_markup=kb_applications(lang),
                parse_mode="HTML",
            )
    finally:
        await repo.close()
