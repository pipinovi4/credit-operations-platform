from locales import BTN_SUPPORT, BTN_ABOUT, BTN_CHANGE_COUNTRY, BTN_MY_APPS, BTN_APPLY, BTN_BACK

BUTTONS = {
    "apply": "📝 Υποβολή αίτησης",
    "support": "🛟 Υποστήριξη",
    "about": "ℹ️ Σχετικά με εμάς",
    "change_country": "🌐 Αλλαγή χώρας",
    "my_apps": "🗂 Οι αιτήσεις μου",
    "back": "⬅️ Πίσω",
    "next": "➡️ Επόμενο",
    "cancel": "❌ Ακύρωση",
    "edit": "✏️ Επεξεργασία",
    "submit": "✅ Υποβολή",
    "return": "🔁 Επιστροφή",
    "choose_field": "🎯 Επιλογή πεδίου",
    "save": "💾 Αποθήκευση",
    "skip": "⏭ Παράλειψη"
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