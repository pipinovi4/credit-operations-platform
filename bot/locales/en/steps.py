# locales/en.py  (US/CA default English)

STEPS = {
    "access_code": {
        "label": "Personal access code",
        "prompt": (
            "🔐 Do you have a personal access code?\n\n"
            "Enter it below — and we’ll activate individual terms."
        ),
        "quick": [{"key": None, "text": "⏭ Skip"}, {"key": "MENU", "text": "⬅️ Menu"}],
        "expected_type": "text",
        "validator": "access_code",
        "validator_error": "Invalid access code. Please check and try again.",
        "hint": "Example: A1B2C3",
    },

    "full_name": {
        "label": "Full name",
        "prompt": "✍️ Please enter your full name exactly as it appears in your passport/ID.",
        "quick": [{"key": "MENU", "text": "⬅️ Menu"}],
        "expected_type": "text",
        "validator": "full_name",
        "validator_error": "Enter a full name without numbers or special characters.",
        "hint": "Example: John Michael Smith",
    },
    "phone": {
        "label": "Phone number",
        "prompt": "📞 Please enter your mobile number.",
        "quick": [
            {"key": "TELEGRAM_PHONE", "type": "contact", "text": "📱 Use my Telegram number"},
            {"key": "MENU", "text": "⬅️ Menu"},
        ],
        "expected_type": "text",
        "validator": "phone",
        "validator_error": "Please enter a valid phone number.",
        "hint": "Example: +14155552671",
    },
    "email": {
        "label": "Email",
        "prompt": "📧 Please enter your email address.",
        "quick": [{"key": "MENU", "text": "⬅️ Menu"}],
        "expected_type": "text",
        "validator": "email",
        "validator_error": "Please enter a valid email address.",
        "hint": "Example: example@mail.com",
    },
    "telegram": {
        "label": "Telegram account",
        "prompt": "🤖 Please provide your Telegram username in the format @username.",
        "quick": [{"key": "MENU", "text": "⬅️ Menu"}],
        "expected_type": "text",
        "hint": "Example: @myusername",
    },
    "loan_amount": {
        "label": "Loan amount",
        "prompt": (
            "💰 Please enter the desired loan amount.\n"
            "Choose one of the options below or enter it manually."
        ),
        "quick": [
            {"key": "MAX", "text": "💳 Maximum possible"},
            {"key": "UNKNOWN", "text": "🤔 Not sure yet"},
            {"key": "SKIP", "text": "⏭ Skip this step"},
            {"key": "MENU", "text": "⬅️ Menu"},
        ],
        "expected_type": "text",
        "validator": "enum",
        "validator_error": "Please enter a valid amount.",
        "hint": "Example: 15000",
    },

    "id_number": {
        "label": "Identifier",
        "prompt": "🆔 Please enter your identification number.",
        "quick": [{"key": "MENU", "text": "⬅️ Menu"}],
        "expected_type": "text",
        "validator": "id_number",
        "validator_error": "Please enter a valid identification number.",
    },

    "reg_address": {
        "label": "Registered address",
        "prompt": "🏠 Please enter your registered address.",
        "quick": [{"key": "MENU", "text": "⬅️ Menu"}],
        "expected_type": "text",
        "validator": "address",
        "validator_error": "Please enter a valid address.",
    },
    "actual_address": {
        "label": "Current address",
        "prompt": "🏠 Please enter your current residential address. If it’s the same — type “Same”.",
        "quick": [{"key": "MENU", "text": "⬅️ Menu"}],
        "expected_type": "text",
        "validator": "address",
        "validator_error": "Please enter a valid address.",
    },

    "dob": {
        "label": "Date of birth",
        "prompt": "📅 Please enter your date of birth (MM/DD/YYYY).",
        "quick": [{"key": "MENU", "text": "⬅️ Menu"}],
        "expected_type": "text",
        "validator": "date",
        "validator_error": "Please enter a date in the format MM/DD/YYYY.",
        "hint": "Example: 04/12/1998",
    },

    "marital_status": {
        "label": "Marital status",
        "prompt": "💬 Please select your marital status.",
        "quick": [
            {"key": "single", "text": "Single"},
            {"key": "married", "text": "Married"},
            {"key": "divorced", "text": "Divorced"},
            {"key": "widowed", "text": "Widowed"},
            {"key": "MENU", "text": "⬅️ Menu"},
        ],
        "expected_type": "text",
        "validator": "enum",
        "validator_error": "Please choose an option from the list.",
    },

    "employment_status": {
        "label": "Employment status",
        "prompt": "🏢 Select your status:",
        "quick": [
            {"key": "Employed", "text": "👔 Employed"},
            {"key": "Business owner / Corporation", "text": "📊 Business owner / Corporation"},
            {"key": "Self-employed", "text": "💼 Self-employed"},
            {"key": "Student", "text": "🎓 Student"},
            {"key": "Retired", "text": "👵 Retired"},
            {"key": "Unemployed", "text": "🚫 Unemployed"},
            {"key": "MENU", "text": "⬅️ Menu"},
        ],
        "expected_type": "text",
        "validator": "enum",
        "validator_error": "Please choose an option from the list.",
    },

    # --- Employed branch ---
    "employer_name": {
        "label": "Employer",
        "prompt": "🏢 Please enter the full name of your employer (company/organization).",
        "quick": [{"key": "MENU", "text": "⬅️ Menu"}],
        "expected_type": "text",
    },
    "employer_reg_address": {
        "label": "Registered address",
        "prompt": "📍 Enter the official registered address of your employer.",
        "quick": [{"key": "MENU", "text": "⬅️ Menu"}],
        "expected_type": "text",
        "validator": "address",
        "validator_error": "Please enter a valid address.",
    },
    "employer_actual_address": {
        "label": "Workplace address",
        "prompt": "📍 Provide the actual workplace address. If it matches the registered one, type “Same”.",
        "quick": [{"key": "MENU", "text": "⬅️ Menu"}],
        "expected_type": "text",
        "validator": "address",
        "validator_error": "Please enter a valid address.",
    },
    "job_title": {
        "label": "Job title",
        "prompt": "💼 Please specify your job title.",
        "quick": [{"key": "MENU", "text": "⬅️ Menu"}],
        "expected_type": "text",
    },
    "income_net_monthly": {
        "label": "Monthly income (net)",
        "prompt": "💵 Enter your average monthly income (after taxes).",
        "quick": [{"key": "MENU", "text": "⬅️ Menu"}],
        "expected_type": "text",
        "validator": "income",
        "validator_error": "Please enter a valid income amount.",
    },
    "income_proof": {
        "label": "Proof of income",
        "prompt": "📑 Select an available proof of income option.",
        "quick": [
            {"key": "2NDFL", "text": "Payslip / Pay stub"},
            {"key": "BANK", "text": "Bank statement"},
            {"key": "EMPLOYER", "text": "Employer certificate"},
            {"key": "OTHER", "text": "Other"},
            {"key": "MENU", "text": "⬅️ Menu"},
        ],
        "expected_type": "text",
        "validator": "enum",
        "validator_error": "Please choose an option from the list.",
    },
    "employment_start_date": {
        "label": "Employment start date",
        "prompt": "📅 Please enter the date you started this job (MM/DD/YYYY).",
        "quick": [{"key": "MENU", "text": "⬅️ Menu"}],
        "expected_type": "text",
        "validator": "date",
        "validator_error": "Please enter a date in the format MM/DD/YYYY.",
    },
    "employer_industry": {
        "label": "Industry",
        "prompt": "🏭 Indicate the industry sector of your employer (e.g. IT, retail, construction, healthcare).",
        "quick": [{"key": "MENU", "text": "⬅️ Menu"}],
        "expected_type": "text",
    },

    # --- Business owner / Corporation ---
    "business_name": {
        "label": "Business name",
        "prompt": "🏢 Please provide the full name of your business.",
        "quick": [{"key": "MENU", "text": "⬅️ Menu"}],
        "expected_type": "text",
    },
    "business_reg_number": {
        "label": "Registration number",
        "prompt": "🆔 Enter your official business registration number.",
        "quick": [{"key": "MENU", "text": "⬅️ Menu"}],
        "expected_type": "text",
    },
    "business_reg_date": {
        "label": "Registration date",
        "prompt": "📅 Provide the date your business was registered (MM/DD/YYYY).",
        "quick": [{"key": "MENU", "text": "⬅️ Menu"}],
        "expected_type": "text",
        "validator": "date",
        "validator_error": "Please enter a date in the format MM/DD/YYYY.",
    },
    "business_turnover_monthly": {
        "label": "Monthly turnover",
        "prompt": "💵 Enter your average monthly business turnover.",
        "quick": [{"key": "MENU", "text": "⬅️ Menu"}],
        "expected_type": "text",
        "validator": "amount",
        "validator_error": "Please enter a valid amount.",
    },
    "business_credit_lines": {
        "label": "Credit lines",
        "prompt": "💳 Does your business have any active credits lines or bank limits? (Yes/No)",
        "quick": [
            {"key": "Yes", "text": "Yes"},
            {"key": "No", "text": "No"},
            {"key": "MENU", "text": "⬅️ Menu"},
        ],
        "expected_type": "text",
        "validator": "yes_no",
        "validator_error": "Please choose “Yes” or “No”.",
    },
    "business_tax_regime": {
        "label": "Tax regime",
        "prompt": "📑 Select your tax regime.",
        "quick": [
            {"key": "Simplified", "text": "Simplified"},
            {"key": "General", "text": "General / Corporate"},
            {"key": "Other", "text": "Other"},
            {"key": "MENU", "text": "⬅️ Menu"},
        ],
        "expected_type": "text",
        "validator": "enum",
        "validator_error": "Please choose an option from the list.",
    },
    "business_doc_upload": {
        "label": "Business documents",
        "prompt": "📂 Upload a supporting document (bank statement or tax report, optional).",
        "quick": [{"key": "MENU", "text": "⬅️ Menu"}],
        "expected_type": "file",
        "validator": "document",
        "validator_error": "Please attach a valid document.",
        "max_files": None,
    },

    # --- Self-employed ---
    "activity_field": {
        "label": "Field of activity",
        "prompt": "📊 Please specify your field of activity (e.g. freelance, consulting, trade, services).",
        "quick": [{"key": "MENU", "text": "⬅️ Menu"}],
        "expected_type": "text",
    },
    "supporting_doc_upload": {
        "label": "Document",
        "prompt": "📂 Upload a supporting document (if available).",
        "quick": [{"key": "MENU", "text": "⬅️ Menu"}],
        "expected_type": "file",
        "validator": "document",
        "validator_error": "Please attach a valid document.",
        "max_files": None,
    },

    # --- Student ---
    "university_name": {
        "label": "Educational institution",
        "prompt": "🎓 Please provide the full name of your educational institution.",
        "quick": [{"key": "MENU", "text": "⬅️ Menu"}],
        "expected_type": "text",
    },
    "study_dates": {
        "label": "Study period",
        "prompt": "📅 Enter your enrollment date and expected graduation date (MM/DD/YYYY - MM/DD/YYYY).",
        "quick": [{"key": "MENU", "text": "⬅️ Menu"}],
        "expected_type": "text",
        "validator": "date_range",
        "validator_error": "Please enter the period in the format MM/DD/YYYY - MM/DD/YYYY.",
        "hint": "Example: 09/01/2020 - 06/30/2024",
    },
    "study_mode": {
        "label": "Study type",
        "prompt": "📚 Select your study type.",
        "quick": [
            {"key": "Full-time", "text": "Full-time"},
            {"key": "Part-time", "text": "Part-time"},
            {"key": "Online", "text": "Online"},
            {"key": "MENU", "text": "⬅️ Menu"},
        ],
        "expected_type": "text",
        "validator": "enum",
        "validator_error": "Please choose an option from the list.",
    },
    "income_present": {
        "label": "Income source",
        "prompt": "💵 Do you currently have a source of income?",
        "quick": [
            {"key": "Yes", "text": "Yes"},
            {"key": "No", "text": "No"},
            {"key": "MENU", "text": "⬅️ Menu"},
        ],
        "expected_type": "text",
        "validator": "yes_no",
        "validator_error": "Please choose “Yes” or “No”.",
    },
    "income_amount": {
        "label": "Income amount",
        "prompt": "💵 Please enter your income amount.",
        "quick": [{"key": "MENU", "text": "⬅️ Menu"}],
        "expected_type": "text",
        "validator": "income",
        "validator_error": "Please enter a valid amount.",
    },
    "guarantor_available": {
        "label": "Guarantor",
        "prompt": "👥 Do you have a guarantor available?",
        "quick": [
            {"key": "Yes", "text": "Yes"},
            {"key": "No", "text": "No"},
            {"key": "MENU", "text": "⬅️ Menu"},
        ],
        "expected_type": "text",
        "validator": "yes_no",
        "validator_error": "Please choose “Yes” or “No”.",
    },
    "guarantor_fullname": {
        "label": "Guarantor full name",
        "prompt": "👤 Please enter the guarantor’s full name.",
        "quick": [{"key": "MENU", "text": "⬅️ Menu"}],
        "expected_type": "text",
        "validator": "full_name",
        "validator_error": "Please enter a valid full name.",
    },
    "guarantor_phone": {
        "label": "Guarantor phone",
        "prompt": "📞 Please enter the guarantor’s phone number.",
        "quick": [{"key": "MENU", "text": "⬅️ Menu"}],
        "expected_type": "text",
        "validator": "phone",
        "validator_error": "Please enter a valid phone number.",
    },
    "guarantor_relation": {
        "label": "Relationship",
        "prompt": "👥 What is your relationship to the guarantor?",
        "quick": [{"key": "MENU", "text": "⬅️ Menu"}],
        "expected_type": "text",
    },

    # --- Retired ---
    "pension_amount": {
        "label": "Pension",
        "prompt": "👵 Please enter your monthly pension amount (after taxes).",
        "quick": [{"key": "MENU", "text": "⬅️ Menu"}],
        "expected_type": "text",
        "validator": "income",
        "validator_error": "Please enter a valid amount.",
    },
    "additional_income": {
        "label": "Additional income",
        "prompt": "💵 Do you have any additional income?",
        "quick": [
            {"key": "Yes", "text": "Yes"},
            {"key": "No", "text": "No"},
            {"key": "MENU", "text": "⬅️ Menu"},
        ],
        "expected_type": "text",
        "validator": "yes_no",
        "validator_error": "Please choose “Yes” or “No”.",
    },
    "additional_income_details": {
        "label": "Additional income details",
        "prompt": "🧾 Please specify the source and amount of your additional income.",
        "quick": [{"key": "MENU", "text": "⬅️ Menu"}],
        "expected_type": "text",
    },
    "assets_owned": {
        "label": "Assets",
        "prompt": "🏡 Do you own any assets (e.g. property, car)?",
        "quick": [
            {"key": "Yes", "text": "Yes"},
            {"key": "No", "text": "No"},
            {"key": "MENU", "text": "⬅️ Menu"},
        ],
        "expected_type": "text",
        "validator": "yes_no",
        "validator_error": "Please choose “Yes” or “No”.",
    },
    "assets_details": {
        "label": "Assets details",
        "prompt": "🏠 Please list your assets (e.g. apartment, car, land, other).",
        "quick": [{"key": "MENU", "text": "⬅️ Menu"}],
        "expected_type": "text",
    },
    "guarantor_optional": {
        "label": "Guarantor (optional)",
        "prompt": "👥 If needed, you may provide a guarantor (full name, phone, relationship). If not, type “None”.",
        "quick": [{"key": "MENU", "text": "⬅️ Menu"}],
        "expected_type": "text",
    },

    # --- Unemployed ---
    "regular_income": {
        "label": "Regular income",
        "prompt": "💵 Do you have any regular source of income (e.g. rental, part-time work)?",
        "quick": [
            {"key": "Yes", "text": "Yes"},
            {"key": "No", "text": "No"},
            {"key": "MENU", "text": "⬅️ Menu"},
        ],
        "expected_type": "text",
        "validator": "yes_no",
        "validator_error": "Please choose “Yes” or “No”.",
    },
    "regular_income_details": {
        "label": "Income details",
        "prompt": "🧾 Please specify the source and amount of your regular income.",
        "quick": [{"key": "MENU", "text": "⬅️ Menu"}],
        "expected_type": "text",
    },

}