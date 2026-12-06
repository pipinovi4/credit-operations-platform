from locales import register

from .titles import TITLES
from .buttons import BUTTONS
from .ui import UI
from .bodies import BODIES
from .steps import STEPS
from .steps_by_country import STEPS_BY_COUNTRY
from .common import COMMON
from .error import ERROR

L10N_EN_GB = {
    "titles": TITLES,
    "buttons": BUTTONS,
    "ui": UI,
    "bodies": BODIES,
    "steps": STEPS,
    "steps_by_country": STEPS_BY_COUNTRY,
    "common": COMMON,
    "error": ERROR,
}


register("en_gb", L10N_EN_GB)

__all__ = ["L10N_EN_GB"]
