STEPS = {

    # -----------------------------------
    # ACCESS CODE
    # -----------------------------------
    "access_code": {
        "label": "व्यक्तिगत कोड",
        "prompt": (
            "🔐 क्या आपके पास व्यक्तिगत एक्सेस-कोड है?\n\n"
            "उसे नीचे दर्ज करें — और हम विशेष निमंत्रण पर उपलब्ध शर्तें सक्रिय करेंगे।"
        ),
        "quick": None,
    },

    # -----------------------------------
    # BASIC INFO
    # -----------------------------------
    "full_name": {
        "label": "पूरा नाम",
        "prompt": (
            "✍️ कृपया अपना पूरा नाम दर्ज करें जैसा कि आपके पासपोर्ट/आईडी में लिखा है।"
        ),
        "quick": None,
    },

    "phone": {
        "label": "फोन नंबर",
        "prompt": (
            "📞 कृपया अपना मोबाइल नंबर अंतरराष्ट्रीय प्रारूप में दर्ज करें "
            "(उदा. +91XXXXXXXXXX)।"
        ),
        "quick": [
            {
                "key": "TELEGRAM_PHONE",
                "type": "contact",
                "text": "📱 Telegram नंबर का उपयोग करें",
            }
        ],
    },

    "email": {
        "label": "Email",
        "prompt": "📧 कृपया अपना ई-मेल पता दर्ज करें।",
        "quick": None,
    },

    "loan_amount": {
        "label": "ऋण राशि",
        "prompt": (
            "💰 कृपया वांछित ऋण राशि दर्ज करें।\n"
            "आप विकल्प चुन सकते हैं या मैन्युअल रूप से राशि लिख सकते हैं।"
        ),
        "quick": [
            {"key": "MAX", "text": "💳 अधिकतम संभव"},
            {"key": "UNKNOWN", "text": "🤔 पता नहीं"},
            {"key": "SKIP", "text": "⏭ चरण छोड़ें"},
        ],
    },

    "id_number": {
        "label": "आईडी नंबर",
        "prompt": "🆔 पहचान संख्या दर्ज करें।",
        "quick": None,
    },

    "reg_address": {
        "label": "पंजीकृत पता",
        "prompt": "🏠 पंजीकृत पता दर्ज करें (आईडी के अनुसार)।",
        "quick": None,
    },

    "actual_address": {
        "label": "वर्तमान पता",
        "prompt": (
            "🏠 अपना वर्तमान आवासीय पता दर्ज करें।\n"
            "यदि वही है — “समान” लिखें।"
        ),
        "quick": None,
    },

    "dob": {
        "label": "जन्म तिथि",
        "prompt": "📅 अपनी जन्मतिथि दर्ज करें (DD/MM/YYYY)।",
        "quick": None,
    },

    # -----------------------------------
    # MARITAL STATUS
    # -----------------------------------
    "marital_status": {
        "label": "वैवाहिक स्थिति",
        "prompt": (
            "💬 कृपया अपनी वैवाहिक स्थिति चुनें।"
        ),
        "quick": [
            {"key": "single", "text": "अविवाहित"},
            {"key": "married", "text": "विवाहित"},
            {"key": "divorced", "text": "तलाकशुदा"},
            {"key": "widowed", "text": "विधवा / विधुर"},
        ],
    },

    # -----------------------------------
    # EMPLOYMENT STATUS
    # -----------------------------------
    "employment_status": {
        "label": "रोजगार स्थिति",
        "prompt": "🏢 अपना स्टेटस चुनें:",
        "quick": [
            {"key": "Employed",  "text": "नौकरीपेशा"},
            {"key": "Business owner / Corporation", "text": "व्यवसायी / कंपनी"},
            {"key": "Self-employed", "text": "स्व-नियोजित"},
            {"key": "Student", "text": "छात्र"},
            {"key": "Retired", "text": "सेवानिवृत्त"},
            {"key": "Unemployed", "text": "बेरोजगार"},
        ],
    },

    # -----------------------------------
    # EMPLOYED
    # -----------------------------------
    "emp_company_name": {
        "label": "कंपनी का नाम",
        "prompt": "🏢 अपने नियोक्ता (कंपनी/संगठन) का पूरा नाम दर्ज करें।",
        "quick": None,
    },

    "emp_company_reg_address": {
        "label": "पंजीकृत पता",
        "prompt": "📍 कंपनी का आधिकारिक पंजीकृत पता दर्ज करें।",
        "quick": None,
    },

    "emp_company_actual_address": {
        "label": "वास्तविक पता",
        "prompt": (
            "📍 वास्तविक कार्यस्थल का पता दर्ज करें।\n"
            "यदि वही है — “समान” लिखें।"
        ),
        "quick": None,
    },

    "emp_job_title": {
        "label": "पदनाम",
        "prompt": "💼 कृपया अपना पदनाम दर्ज करें।",
        "quick": None,
    },

    "emp_monthly_income_net": {
        "label": "आय/माह (नेट)",
        "prompt": "💵 अपनी औसत मासिक आय दर्ज करें (करों के बाद)।",
        "quick": None,
    },

    "emp_income_proof": {
        "label": "आय का प्रमाण",
        "prompt": (
            "📑 आय का प्रमाण प्रदान करने का प्रकार चुनें।"
        ),
        "quick": [
            {"key": "PAYSLIP", "text": "वेतन पर्ची"},
            {"key": "BANK", "text": "बैंक स्टेटमेंट"},
            {"key": "EMPLOYER", "text": "नियोक्ता प्रमाण पत्र"},
            {"key": "OTHER", "text": "अन्य"},
        ],
    },

    "emp_job_start_date": {
        "label": "नौकरी शुरू",
        "prompt": "📅 नौकरी प्रारंभ की तिथि दर्ज करें।",
        "quick": None,
    },

    "emp_industry": {
        "label": "उद्योग क्षेत्र",
        "prompt": "🏭 नियोक्ता का उद्योग क्षेत्र बताएं।",
        "quick": None,
    },

    # -----------------------------------
    # BUSINESS OWNER
    # -----------------------------------
    "biz_name": {
        "label": "व्यवसाय का नाम",
        "prompt": "🏢 कृपया अपने व्यवसाय का पूरा नाम दर्ज करें।",
        "quick": None,
    },

    "biz_reg_number": {
        "label": "पंजीकरण नंबर",
        "prompt": "🆔 अपना व्यावसायिक पंजीकरण नंबर दर्ज करें।",
        "quick": None,
    },

    "biz_reg_date": {
        "label": "पंजीकरण तिथि",
        "prompt": "📅 व्यवसाय की पंजीकरण तिथि दर्ज करें।",
        "quick": None,
    },

    "biz_monthly_turnover": {
        "label": "महीना टर्नओवर",
        "prompt": "💵 औसत मासिक कारोबार (टर्नओवर) दर्ज करें।",
        "quick": None,
    },

    "biz_has_credit_lines": {
        "label": "क्रेडिट लाइनें",
        "prompt": "💳 क्या आपके व्यवसाय के पास सक्रिय क्रेडिट लाइनें हैं?",
        "quick": [
            {"key": "Yes", "text": "हाँ"},
            {"key": "No", "text": "नहीं"},
        ],
    },

    "biz_tax_regime": {
        "label": "कर प्रणाली",
        "prompt": "📑 अपनी कर प्रणाली चुनें।",
        "quick": [
            {"key": "Simple", "text": "सरल"},
            {"key": "General", "text": "सामान्य"},
            {"key": "Other", "text": "अन्य"},
        ],
    },

    "biz_upload_doc": {
        "label": "व्यवसाय दस्तावेज़",
        "prompt": "📂 कोई सहायक दस्तावेज़ (टैक्स/बैंक) अपलोड करें।",
        "quick": None,
    },

    # -----------------------------------
    # SELF EMPLOYED
    # -----------------------------------
    "self_activity_field": {
        "label": "क्षेत्र",
        "prompt": "📊 अपने काम का क्षेत्र बताएं (फ्रीलांस/सेवा/कंसल्टिंग आदि)।",
        "quick": None,
    },

    "self_monthly_income_net": {
        "label": "आय/माह",
        "prompt": "💵 अपनी औसत मासिक आय दर्ज करें।",
        "quick": None,
    },

    "self_income_proof": {
        "label": "आय प्रमाण",
        "prompt": "📑 आप अपनी आय कैसे प्रमाणित कर सकते हैं?",
        "quick": [
            {"key": "BANK", "text": "बैंक स्टेटमेंट"},
            {"key": "TAX", "text": "टैक्स रिटर्न"},
            {"key": "CONTRACTS", "text": "क्लाइंट अनुबंध"},
            {"key": "OTHER", "text": "अन्य"},
        ],
    },

    "self_upload_doc": {
        "label": "दस्तावेज़ अपलोड",
        "prompt": "📂 कोई सहायक दस्तावेज़ अपलोड करें (यदि उपलब्ध हो)।",
        "quick": None,
    },

    # -----------------------------------
    # STUDENT
    # -----------------------------------
    "stud_school_name": {
        "label": "शैक्षणिक संस्थान",
        "prompt": "🎓 कृपया अपने संस्थान का पूरा नाम दर्ज करें।",
        "quick": None,
    },

    "stud_dates": {
        "label": "पढ़ाई की अवधि",
        "prompt": "📅 पढ़ाई शुरू और समाप्त होने की तिथि दर्ज करें।",
        "quick": None,
    },

    "stud_study_type": {
        "label": "अध्ययन प्रकार",
        "prompt": "📚 अध्ययन का प्रकार चुनें:",
        "quick": [
            {"key": "Full-time", "text": "पूर्णकालिक"},
            {"key": "Part-time", "text": "अंशकालिक"},
            {"key": "Online", "text": "ऑनलाइन"},
        ],
    },

    "stud_has_income": {
        "label": "आय उपलब्ध?",
        "prompt": "💵 क्या आपके पास कोई आय का स्रोत है?",
        "quick": [
            {"key": "Yes", "text": "हाँ"},
            {"key": "No", "text": "नहीं"},
        ],
    },

    "stud_has_guarantor": {
        "label": "गारंटर?",
        "prompt": "👥 क्या आपके पास कोई गारंटर है?",
        "quick": [
            {"key": "Yes", "text": "हाँ"},
            {"key": "No", "text": "नहीं"},
        ],
    },

    # -----------------------------------
    # RETIRED
    # -----------------------------------
    "ret_pension_amount": {
        "label": "पेंशन",
        "prompt": "👵 अपनी मासिक पेंशन दर्ज करें।",
        "quick": None,
    },

    "ret_additional_income": {
        "label": "अतिरिक्त आय",
        "prompt": "💵 कोई अतिरिक्त आय है?",
        "quick": [
            {"key": "Yes", "text": "हाँ"},
            {"key": "No", "text": "नहीं"},
        ],
    },

    "ret_assets_owned": {
        "label": "संपत्ति",
        "prompt": "🏡 क्या आपके पास संपत्ति है?",
        "quick": [
            {"key": "Yes", "text": "हाँ"},
            {"key": "No", "text": "नहीं"},
        ],
    },

    "ret_guarantor_optional": {
        "label": "गारंटर (वैकल्पिक)",
        "prompt": (
            "👥 आवश्यकता होने पर गारंटर की जानकारी दें:\n"
            "— पूरा नाम\n— फोन नंबर\n— संबंध\n"
            "यदि नहीं — “कोई नहीं” लिखें।"
        ),
        "quick": None,
    },

    # -----------------------------------
    # UNEMPLOYED
    # -----------------------------------
    "unemp_regular_income": {
        "label": "नियमित आय",
        "prompt": "💵 क्या आपके पास कोई नियमित आय है?",
        "quick": [
            {"key": "Yes", "text": "हाँ"},
            {"key": "No", "text": "नहीं"},
        ],
    },

    "unemp_assets_owned": {
        "label": "संपत्ति",
        "prompt": "🏡 क्या आपके पास संपत्ति है?",
        "quick": [
            {"key": "Yes", "text": "हाँ"},
            {"key": "No", "text": "नहीं"},
        ],
    },

    "unemp_guarantor_optional": {
        "label": "गारंटर (वैकल्पिक)",
        "prompt": (
            "👥 आवश्यकता होने पर गारंटर की जानकारी दें:\n"
            "पूरा नाम, फोन, संबंध"
        ),
        "quick": None,
    },

    # -----------------------------------
    # EXTRA / UNIVERSAL
    # -----------------------------------
    "extra_assets": {
        "label": "संपत्ति (अतिरिक्त)",
        "prompt": "🏡 क्या आपके पास संपत्ति है?",
        "quick": [
            {"key": "Yes", "text": "हाँ"},
            {"key": "No", "text": "नहीं"},
        ],
    },

    "extra_assets_collateral": {
        "label": "संपत्ति गिरवी?",
        "prompt": "🏦 क्या आप संपत्ति गिरवी रखकर ऋण लेना चाहेंगे?",
        "quick": [
            {"key": "Yes", "text": "हाँ"},
            {"key": "No", "text": "नहीं"},
        ],
    },

    "extra_additional_income": {
        "label": "अतिरिक्त आय",
        "prompt": "💵 कोई अतिरिक्त आय है?",
        "quick": [
            {"key": "Yes", "text": "हाँ"},
            {"key": "No", "text": "नहीं"},
        ],
    },

    "extra_emergency_contact": {
        "label": "आपात संपर्क",
        "prompt": (
            "☎️ आपातकालीन संपर्क दर्ज करें (वैकल्पिक):\n"
            "नाम, फोन नंबर, संबंध"
        ),
        "quick": None,
    },


    # -----------------------------------
    # FINAL
    # -----------------------------------
    "final_note": {
        "label": "समाप्ति",
        "prompt": "✅ धन्यवाद! विशेषज्ञ जल्द ही आपसे संपर्क करेगा।",
        "quick": None,
    },
}

__all__ = ["STEPS"]
