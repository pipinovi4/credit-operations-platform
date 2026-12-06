from locales import BTN_SUPPORT, BTN_ABOUT, BTN_CHANGE_COUNTRY, BTN_MY_APPS, BTN_APPLY, BTN_BACK

BUTTONS = {
    "apply": "📝 Submit application",
    "support": "🛟 Support",
    "about": "ℹ️ About the service",
    "change_country": "🌐 Change country",
    "my_apps": "🗂 My applications",
    "back": "⬅️ Back",
    "next": "➡️ Next",
    "cancel": "❌ Cancel",
    "edit": "✏️ Edit",
    "submit": "✅ Submit",
    "return": "🔁 Return",
    "choose_field": "🎯 Select field",
    "save": "💾 Save",
    "skip": "⏭ Skip"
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