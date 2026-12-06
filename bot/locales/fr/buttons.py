from locales import BTN_SUPPORT, BTN_ABOUT, BTN_CHANGE_COUNTRY, BTN_MY_APPS, BTN_APPLY, BTN_BACK

BUTTONS = {
    "apply": "📝 Faire une demande",
    "support": "🛟 Support",
    "about": "ℹ️ À propos",
    "change_country": "🌐 Changer de pays",
    "my_apps": "🗂 Mes demandes",
    "back": "⬅️ Retour",
    "next": "➡️ Suivant",
    "cancel": "❌ Annuler",
    "edit": "✏️ Modifier",
    "submit": "✅ Envoyer",
    "return": "🔁 Retourner",
    "choose_field": "🎯 Choisir un champ",
    "save": "💾 Enregistrer",
    "skip": "⏭ Passer"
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