from locales import BTN_SUPPORT, BTN_ABOUT, BTN_CHANGE_COUNTRY, BTN_MY_APPS, BTN_APPLY, BTN_BACK

BUTTONS = {
    "apply": "📝 आवेदन करें",
    "support": "🛟 सहायता",
    "about": "ℹ️ हमारे बारे में",
    "change_country": "🌐 देश बदलें",
    "my_apps": "🗂 मेरे आवेदन",
    "back": "⬅️ वापस",
    "next": "➡️ आगे",
    "cancel": "❌ रद्द करें",
    "edit": "✏️ बदलें",
    "submit": "✅ भेजें",
    "return": "🔁 वापस जाएँ",
    "choose_field": "🎯 फ़ील्ड चुनें",
    "save": "💾 सहेजें",
    "skip": "⏭ छोड़ें"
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