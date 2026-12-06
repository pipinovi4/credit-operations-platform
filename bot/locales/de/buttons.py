from locales import BTN_SUPPORT, BTN_ABOUT, BTN_CHANGE_COUNTRY, BTN_MY_APPS, BTN_APPLY, BTN_BACK

BUTTONS = {
    "apply": "📝 Antrag stellen",
    "support": "🛟 Support",
    "about": "ℹ️ Über uns",
    "change_country": "🌐 Land ändern",
    "my_apps": "🗂 Meine Anträge",
    "back": "⬅️ Zurück",
    "next": "➡️ Weiter",
    "cancel": "❌ Abbrechen",
    "edit": "✏️ Bearbeiten",
    "submit": "✅ Senden",
    "return": "🔁 Zurückkehren",
    "choose_field": "🎯 Feld wählen",
    "save": "💾 Speichern",
    "skip": "⏭ Überspringen"
}

BUTTONS.update({
    BTN_SUPPORT: BUTTONS["support"],
    BTN_ABOUT: BUTTONS["about"],
    BTN_CHANGE_COUNTRY: BUTTONS["change_country"],
    BTN_MY_APPS: BUTTONS["my_apps"],
    BTN_APPLY: BUTTONS["apply"],
    BTN_BACK: BUTTONS["back"],
})

__all__ = [
    "BUTTONS"
]