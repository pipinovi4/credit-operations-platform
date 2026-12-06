STEPS = {

    # ----------------------
    # ACCESS CODE
    # ----------------------
    # ----------------------
    # BASIC
    # ----------------------
    "full_name": {
        "label": "الاسم الكامل",
        "prompt": (
            "✍️ يرجى إدخال اسمك الكامل كما في جواز السفر.\n\n"
            "ℹ️ أدخل إجاباتك مباشرة في الرسائل."
        ),
        "quick": None,
    },

    "phone": {
        "label": "رقم الهاتف",
        "prompt": (
            "📞 يرجى إدخال رقم هاتفك بالتنسيق +971XXXXXXXXX.\n\n"
            "📲 يمكنك مشاركة الرقم أو إدخاله يدويًا."
        ),
        "quick": None,
    },

    "email": {
        "label": "البريد الإلكتروني",
        "prompt": "📧 يرجى إدخال بريدك الإلكتروني.",
        "quick": None,
    },

    "loan_amount": {
        "label": "مبلغ القرض",
        "prompt": (
            "💰 أدخل مبلغ القرض المطلوب.\n"
            "اختر خيارًا أو أدخل يدويًا."
        ),
        "quick": [
            {"key": "max",      "text": "💳 الحد الأقصى"},
            {"key": "not_sure", "text": "🤔 غير متأكد"},
            {"key": "skip",     "text": "⏭ تخطي"},
        ],
    },

    # ----------------------
    # AE-SPECIFIC FIELDS
    # ----------------------



    # ----------------------
    # MARITAL STATUS
    # ----------------------
    "marital_status": {
        "label": "الحالة الاجتماعية",
        "prompt": "💬 يرجى اختيار حالتك الاجتماعية.",
        "quick": [
            {"key": "single",   "text": "أعزب / عزباء"},
            {"key": "married",  "text": "متزوج / متزوجة"},
            {"key": "divorced", "text": "مطلق / مطلقة"},
            {"key": "widowed",  "text": "أرمل / أرملة"},
        ],
    },

    # ----------------------
    # EMPLOYMENT STATUS
    # ----------------------
    "employment_status": {
        "label": "الحالة الوظيفية",
        "prompt": "🏢 اختر حالتك:",
        "quick": [
            {"key": "Employed",                     "text": "موظف"},
            {"key": "Business owner / Corporation", "text": "صاحب عمل / شركة"},
            {"key": "Self-employed",                "text": "عمل حر"},
            {"key": "Student",                      "text": "طالب"},
            {"key": "Retired",                      "text": "متقاعد"},
            {"key": "Unemployed",                   "text": "عاطل"},
        ],
    },

    # ----------------------
    # EMPLOYED BRANCH
    # ----------------------
    "employee_employer_name": {
        "label": "اسم جهة العمل",
        "prompt": "🏢 اسم جهة العمل.",
        "quick": None,
    },

    "employee_registered_address": {
        "label": "العنوان المسجل",
        "prompt": "📍 العنوان المسجل.",
        "quick": None,
    },

    "employee_actual_address": {
        "label": "العنوان الفعلي",
        "prompt": "📍 العنوان الفعلي. إذا نفسه → اكتب نفسه.",
        "quick": None,
    },

    "employee_job_title": {
        "label": "المسمى الوظيفي",
        "prompt": "💼 المسمى الوظيفي.",
        "quick": None,
    },

    "employee_income": {
        "label": "الدخل الشهري",
        "prompt": "💵 الدخل الشهري (صافي).",
        "quick": None,
    },

    "employee_income_proof": {
        "label": "إثبات الدخل",
        "prompt": "📑 إثبات الدخل.",
        "quick": [
            {"key": "PAYSLIP", "text": "قسيمة راتب"},
            {"key": "BANK",    "text": "كشف حساب"},
            {"key": "CERT",    "text": "شهادة"},
            {"key": "OTHER",   "text": "أخرى"},
        ],
    },

    "employee_job_start_date": {
        "label": "تاريخ بدء العمل",
        "prompt": "📅 تاريخ بدء العمل.",
        "quick": None,
    },

    "employee_industry": {
        "label": "القطاع",
        "prompt": "🏭 قطاع جهة العمل.",
        "quick": None,
    },

    # ----------------------
    # BUSINESS
    # ----------------------
    "biz_name": {
        "label": "اسم الشركة",
        "prompt": "🏢 اسم الشركة.",
        "quick": None,
    },

    "biz_reg_number": {
        "label": "رقم السجل",
        "prompt": "🆔 رقم الرخصة / السجل.",
        "quick": None,
    },

    "biz_reg_date": {
        "label": "تاريخ التسجيل",
        "prompt": "📅 تاريخ التسجيل.",
        "quick": None,
    },

    "biz_turnover": {
        "label": "التداول الشهري",
        "prompt": "💵 التداول الشهري.",
        "quick": None,
    },

    "biz_credit_lines": {
        "label": "خطوط الائتمان",
        "prompt": "💳 هل توجد خطوط ائتمان؟",
        "quick": [
            {"key": "Yes", "text": "نعم"},
            {"key": "No",  "text": "لا"},
        ],
    },

    "biz_tax_regime": {
        "label": "النظام الضريبي",
        "prompt": "📑 النظام الضريبي.",
        "quick": None,
    },

    "biz_doc_upload": {
        "label": "المستند",
        "prompt": "📂 تحميل مستند (اختياري).",
        "quick": None,
    },

    # ----------------------
    # SELF-EMPLOYED
    # ----------------------
    "self_field": {
        "label": "مجال العمل",
        "prompt": "📊 مجال العمل.",
        "quick": None,
    },

    "self_income": {
        "label": "الدخل الشهري",
        "prompt": "💵 الدخل الشهري.",
        "quick": None,
    },

    "self_income_proof": {
        "label": "إثبات الدخل",
        "prompt": "📑 إثبات الدخل.",
        "quick": None,
    },

    "self_doc_upload": {
        "label": "المستند",
        "prompt": "📂 تحميل مستند.",
        "quick": None,
    },

    # ----------------------
    # STUDENT
    # ----------------------
    "student_institution": {
        "label": "المؤسسة التعليمية",
        "prompt": "🎓 اسم المؤسسة التعليمية.",
        "quick": None,
    },

    "student_dates": {
        "label": "التواريخ",
        "prompt": "📅 تاريخ البدء والانتهاء.",
        "quick": None,
    },

    "student_study_type": {
        "label": "نوع الدراسة",
        "prompt": "📚 نوع الدراسة.",
        "quick": None,
    },

    "student_has_income": {
        "label": "هل يوجد دخل؟",
        "prompt": "💵 هل يوجد دخل؟",
        "quick": None,
    },

    "student_income_details": {
        "label": "تفاصيل الدخل",
        "prompt": "💵 إذا نعم → أدخل التفاصيل.",
        "quick": None,
    },

    "student_guarantor": {
        "label": "كفيل",
        "prompt": "👥 هل يوجد كفيل؟",
        "quick": None,
    },

    # ----------------------
    # RETIRED
    # ----------------------
    "retired_pension": {
        "label": "المعاش",
        "prompt": "👵 مبلغ المعاش.",
        "quick": None,
    },

    "retired_add_income": {
        "label": "دخل إضافي",
        "prompt": "💵 دخل إضافي.",
        "quick": None,
    },

    "retired_assets": {
        "label": "الأصول",
        "prompt": "🏡 أصول.",
        "quick": None,
    },

    "retired_guarantor": {
        "label": "كفيل",
        "prompt": "👥 كفيل (اختياري).",
        "quick": None,
    },

    # ----------------------
    # UNEMPLOYED
    # ----------------------
    "unemployed_regular_income": {
        "label": "دخل منتظم؟",
        "prompt": "💵 دخل منتظم؟",
        "quick": None,
    },

    "unemployed_regular_income_details": {
        "label": "تفاصيل الدخل",
        "prompt": "📄 إذا نعم → التفاصيل.",
        "quick": None,
    },

    "unemployed_assets": {
        "label": "الأصول",
        "prompt": "هل لديك أصول؟",
        "quick": None,
    },

    "unemployed_guarantor": {
        "label": "كفيل",
        "prompt": "👥 كفيل (اختياري).",
        "quick": None,
    },

    # ----------------------
    # EXTRA
    # ----------------------
    "extra_assets": {
        "label": "أصول إضافية",
        "prompt": "🏡 أصول إضافية؟",
        "quick": None,
    },

    "extra_income": {
        "label": "دخل إضافي",
        "prompt": "💵 دخل إضافي؟",
        "quick": None,
    },

    "extra_emergency_contact": {
        "label": "جهة اتصال للطوارئ",
        "prompt": "👥 جهة اتصال للطوارئ.",
        "quick": None,
    },



    "upload_ack_1ofN": {
        "label": "تم الرفع",
        "prompt": "✅ تم استلام الملف {i}/{n}.",
        "quick": None,
    },

    "upload_all_received": {
        "label": "اكتمال الرفع",
        "prompt": "✅ تم استلام جميع الملفات.",
        "quick": None,
    },
}

__all__ = ["STEPS"]
