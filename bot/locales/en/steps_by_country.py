STEPS_BY_COUNTRY = {
    "US": {
        "phone": {
            "prompt": "📞 Please enter your mobile number in the format +1XXXXXXXXXX.",
            "hint": "Example: +14155552671",
        },
        "id_number": {
            "label": "Social Security Number (SSN)",
            "prompt": "🆔 Please provide your SSN (9 digits).",
            "validator": "id_number",
            "validator_error": "Please enter a valid SSN (9 digits).",
            "hint": "Example: 123456789",
        },
    },
    "CA": {
        "phone": {
            "prompt": "📞 Please enter your mobile number in the format +1XXXXXXXXXX.",
            "hint": "Example: +14165551234",
        },
        "id_number": {
            "label": "Social Insurance Number (SIN)",
            "prompt": "🆔 Please provide your SIN (9 digits).",
            "validator": "id_number",
            "validator_error": "Please enter a valid SIN (9 digits).",
            "hint": "Example: 123456789",
        },
    },
}