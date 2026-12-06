# locales/en_gb.py (United Kingdom English)

from locales.en import STEPS as BASE_STEPS, STEPS_BY_COUNTRY as BASE_BY_COUNTRY

# shallow copy is enough if you reassign nested dicts you override
STEPS = dict(BASE_STEPS)

# UK-specific common wording tweaks
STEPS["employer_name"] = dict(
    STEPS["employer_name"],
    prompt="🏢 Please enter the full name of your employer (organisation/company).",
)
STEPS["employment_status"] = dict(
    STEPS["employment_status"], prompt="🏢 Select your status:"
)

STEPS_BY_COUNTRY = dict(BASE_BY_COUNTRY)
STEPS_BY_COUNTRY["GB"] = {
    "phone": {
        "prompt": "📞 Please enter your mobile number in the format +44XXXXXXXXXX.",
        "hint": "Example: +447911123456",
    },
    "dob": {
        "prompt": "📅 Please enter your date of birth (DD/MM/YYYY).",
        "validator_error": "Please enter a date in the format DD/MM/YYYY.",
        "hint": "Example: 12/04/1998",
    },
    "id_number": {
        "label": "National Insurance Number (NIN)",
        "prompt": "🆔 Please provide your NIN (format: AB123456C).",
        "validator": "id_number",
        "validator_error": "Please enter a valid NIN (e.g. AB123456C).",
        "hint": "Example: AB123456C",
    },
}