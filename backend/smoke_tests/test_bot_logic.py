from __future__ import annotations

import pytest

from constants.country_maps import COUNTRY_TITLE, LANG_BY_COUNTRY
from locales import core as l10n
from services.validators.email import validate_email
from services.validators.yes_no import validate_yes_no
from wizard.step import Step


@pytest.fixture(autouse=True)
def isolated_locale_registry():
    original = dict(l10n.L10N)
    l10n.L10N.clear()
    yield
    l10n.L10N.clear()
    l10n.L10N.update(original)


def test_locale_registry_resolves_dotted_keys_and_english_fallback():
    l10n.register("en", {"buttons": {"back": "Back"}, "welcome": "Hello {name}"})
    l10n.register("de", {"buttons": {"back": "Zurück"}})

    assert l10n.translate("de", "buttons.back") == "Zurück"
    assert l10n.translate("fr", "buttons.back") == "Back"
    assert l10n.translate("fr", "welcome", name="Ada") == "Hello Ada"


def test_locale_registry_rejects_missing_key():
    l10n.register("en", {"known": "Known"})

    with pytest.raises(l10n.L10NError, match="Missing translation key"):
        l10n.translate("en", "unknown")


def test_country_configuration_maps_supported_defaults():
    assert LANG_BY_COUNTRY["IN"] == "hi"
    assert LANG_BY_COUNTRY["DE"] == "de"
    assert LANG_BY_COUNTRY["US"] == "en"
    assert COUNTRY_TITLE["GB"].endswith("United Kingdom")


@pytest.mark.parametrize(
    ("countries", "country", "expected"),
    [
        (None, "US", True),
        (["ALL"], "AE", True),
        (["DE", "FR"], "US", False),
    ],
)
def test_wizard_step_country_filter(countries, country, expected):
    assert Step("sample", countries=countries).allowed(country) is expected


@pytest.mark.anyio
async def test_bot_validators_preserve_canonical_values_and_reject_bad_input():
    assert await validate_email("applicant@example.com") == (
        True,
        "applicant@example.com",
    )
    assert await validate_email("not-an-email") == (False, "errors.invalid_email")
    assert await validate_yes_no("Yes") == (True, "Yes")
    invalid_yes_no = await validate_yes_no("Maybe")
    assert invalid_yes_no[0] is False
    assert invalid_yes_no[1]
