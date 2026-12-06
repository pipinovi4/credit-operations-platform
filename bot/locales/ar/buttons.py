from locales import BTN_SUPPORT, BTN_ABOUT, BTN_CHANGE_COUNTRY, BTN_MY_APPS, BTN_APPLY, BTN_BACK

BUTTONS = {
    "apply": "📝 تقديم طلب",
    "support": "🛟 الدعم",
    "about": "ℹ️ من نحن",
    "change_country": "🌐 تغيير الدولة",
    "my_apps": "🗂 طلباتي",
    "back": "⬅️ رجوع",
    "next": "➡️ التالي",
    "cancel": "❌ إلغاء",
    "edit": "✏️ تعديل",
    "submit": "✅ إرسال",
    "return": "🔁 رجوع",
    "choose_field": "🎯 اختيار حقل",
    "save": "💾 حفظ",
    "skip": "⏭ تخطي"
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