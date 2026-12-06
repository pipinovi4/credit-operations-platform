from __future__ import annotations

from constants.callbacks import CB_OFFER_ACCEPT, CB_OFFER_BACK
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from locales import translate as t


def kb_offer_confirm(lang: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    t(lang, "buttons.back"), callback_data=CB_OFFER_BACK
                ),
                InlineKeyboardButton(
                    t(lang, "buttons.submit"), callback_data=CB_OFFER_ACCEPT
                ),
            ],
        ]
    )