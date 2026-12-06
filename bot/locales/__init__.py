from __future__ import annotations

# Core API
from .core import translate, register, L10N
from .common import WELCOME_TEXT

# Action identifiers (used in handlers and keyboards)
BTN_SUPPORT        = "support"
BTN_ABOUT          = "about"
BTN_CHANGE_COUNTRY = "change_country"
BTN_MY_APPS        = "my_apps"
BTN_APPLY          = "apply"
BTN_BACK           = "back"

# ---------------------------------------------------------
# Re-export
# ---------------------------------------------------------

def load_all_locales() -> None:
    import importlib
    import pkgutil
    from . import __path__  # type: ignore

    for m in pkgutil.iter_modules(__path__):
        name = m.name
        # load only language packages, skip helper modules
        if name.startswith("_"):
            continue
        if name in ("core", "common"):
            continue
        importlib.import_module(f"{__name__}.{name}")

__all__ = [
    # Core API
    "translate",
    "register",
    "L10N",
    "load_all_locales",

    # Global UI snippets
    "WELCOME_TEXT",

    # Button IDs
    "BTN_SUPPORT",
    "BTN_ABOUT",
    "BTN_CHANGE_COUNTRY",
    "BTN_MY_APPS",
    "BTN_APPLY",
    "BTN_BACK",
]
