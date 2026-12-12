from typing import Any

from app.nlp.indian_languages import LANGUAGE_BY_CODE

# Curated translations for backend-generated questions, deliverables, roadmap titles, and statuses.
# Technical terms (API, HTTPS, UI/UX, MVP, etc.) are preserved in English for developer clarity.
_QUESTION_TEMPLATES: dict[str, dict[str, str]] = {
    "hi": {
        "How would you like customers to pay for their orders?": "ग्राहक अपने ऑर्डर का भुगतान कैसे करेंगे?",
        "Who should be able to access the website?": "वेबसाइट का उपयोग कौन-कौन कर सकेगा?",
        "Do you need different access levels for team members or admins?": "क्या टीम के सदस्यों या एडमिन के लिए अलग-अलग एक्सेस स्तर चाहिए?",
        "What kind of information or files will users need to save or upload?": "उपयोगकर्ताओं को किस प्रकार की जानकारी या फाइलें सेव या अपलोड करनी होंगी?",
        "How would you like customers to receive updates about their orders?": "ग्राहकों को उनके ऑर्डर की जानकारी कैसे मिलनी चाहिए?",
        "Are there any existing tools or services you want this connected to?": "क्या कोई मौजूदा टूल या सेवा है जिसे आप इससे जोड़ना चाहते हैं?",
        "Will the platform handle sensitive personal, health, or financial information?": "क्या यह प्लेटफॉर्म संवेदनशील व्यक्तिगत, स्वास्थ्य या वित्तीय जानकारी संभालेगा?",
        "Do you already have a website domain or hosting account?": "क्या आपके पास पहले से वेबसाइट डोमेन या होस्टिंग अकाउंट है?",
        "What visual style, color palette, or brand feel would you like for the design?": "डिज़ाइन के लिए आप किस तरह का विज़ुअल स्टाइल, रंग या ब्रांड लुक चाहते हैं?",
        "Would you like to update items, prices, or content yourself through an admin dashboard?": "क्या आप एडमिन डैशबोर्ड के माध्यम से आइटम, कीमतें या सामग्री स्वयं अपडेट करना चाहेंगे?",
        "What is your target launch timeframe, and would you prefer to launch core features first?": "आपका लक्षित लॉन्च समय क्या है, और क्या आप पहले मुख्य फीचर्स लॉन्च करना चाहेंगे?",
    },
    "te": {
        "How would you like customers to pay for their orders?": "కస్టమర్లు తమ ఆర్డర్లకు ఎలా చెల్లించాలని మీరు కోరుకుంటున్నారు?",
        "Who should be able to access the website?": "ఈ వెబ్‌సైట్‌ను ఎవరు ఉపయోగించగలగాలి?",
        "Do you need different access levels for team members or admins?": "టీమ్ సభ్యులు లేదా అడ్మిన్ల కోసం వేర్వేరు యాక్సెస్ స్థాయిలు అవసరమా?",
        "What kind of information or files will users need to save or upload?": "వినియోగదారులు ఎలాంటి సమాచారం లేదా ఫైళ్లను సేవ్ చేయాలి లేదా అప్‌లోడ్ చేయాలి?",
        "How would you like customers to receive updates about their orders?": "కస్టమర్లు తమ ఆర్డర్ల గురించి అప్‌డేట్లను ఎలా పొందాలని మీరు కోరుకుంటున్నారు?",
        "Are there any existing tools or services you want this connected to?": "దీనిని మీరు కనెక్ట్ చేయాలనుకుంటున్న ప్రస్తుత టూల్స్ లేదా సర్వీసులు ఏవైనా ఉన్నాయా?",
        "Will the platform handle sensitive personal, health, or financial information?": "ఈ ప్లాట్‌ఫారమ్ సున్నితమైన వ్యక్తిగత, ఆరోగ్య లేదా ఆర్థిక సమాచారాన్ని నిర్వహిస్తుందా?",
        "Do you already have a website domain or hosting account?": "మీకు ఇప్పటికే వెబ్‌సైట్ డొమైన్ లేదా హోస్టింగ్ ఖాతా ఉందా?",
        "What visual style, color palette, or brand feel would you like for the design?": "డిజైన్ కోసం మీరు ఎలాంటి విజువల్ స్టైల్ లేదా రంగులను కోరుకుంటున్నారు?",
        "Would you like to update items, prices, or content yourself through an admin dashboard?": "అడ్మిన్ డ్యాష్‌బోర్డ్ ద్వారా అంశాలు, ధరలు లేదా కంటెంట్‌ను మీరే అప్‌డేట్ చేయాలనుకుంటున్నారా?",
        "What is your target launch timeframe, and would you prefer to launch core features first?": "మీరు ఎప్పటిలోగా లాంచ్ చేయాలనుకుంటున్నారు, మరియు ముందుగా ప్రధాన ఫీచర్లను లాంచ్ చేయాలనుకుంటున్నారా?",
    },
    "ta": {
        "How would you like customers to pay for their orders?": "வாடிக்கையாளர்கள் தங்கள் ஆர்டர்களுக்கு எவ்வாறு பணம் செலுத்த வேண்டும்?",
        "Who should be able to access the website?": "இணையதளத்தை யார் அணுக வேண்டும்?",
        "Do you need different access levels for team members or admins?": "குழு உறுப்பினர்கள் அல்லது நிர்வாகிகளுக்கு வெவ்வேறு அணுகல் நிலைகள் தேவையா?",
        "What kind of information or files will users need to save or upload?": "பயனர்கள் எந்த வகையான தகவல்கள் அல்லது கோப்புகளைச் சேமிக்க அல்லது பதிவேற்ற வேண்டும்?",
        "How would you like customers to receive updates about their orders?": "வாடிக்கையாளர்கள் தங்கள் ஆர்டர் பற்றிய தகவல்களை எவ்வாறு பெற வேண்டும்?",
        "Are there any existing tools or services you want this connected to?": "இதனுடன் இணைக்க வேண்டிய தற்போதைய கருவிகள் அல்லது சேவைகள் ஏதேனும் உள்ளதா?",
        "Will the platform handle sensitive personal, health, or financial information?": "இந்தத் தளம் முக்கியமான தனிப்பட்ட, சுகாதார அல்லது நிதி தகவல்களைக் கையாளுமா?",
        "Do you already have a website domain or hosting account?": "உங்களிடம் ஏற்கனவே டொமைன் அல்லது ஹோஸ்டிங் கணக்கு உள்ளதா?",
        "What visual style, color palette, or brand feel would you like for the design?": "வடிவமைப்பிற்கு எந்த வகையான தோற்றம், வண்ணங்கள் அல்லது பிராண்ட் பாணியை விரும்புகிறீர்கள்?",
        "Would you like to update items, prices, or content yourself through an admin dashboard?": "நிர்வாக டாஷ்போர்டு மூலம் பொருட்கள், விலைகள் அல்லது உள்ளடக்கத்தை நீங்களே புதுப்பிக்க விரும்புகிறீர்களா?",
        "What is your target launch timeframe, and would you prefer to launch core features first?": "உங்கள் இலக்கு வெளியீட்டு காலம் என்ன, முதலில் முக்கிய அம்சங்களை வெளியிட விரும்புகிறீர்களா?",
    },
    "ur": {
        "How would you like customers to pay for their orders?": "گاہک اپنے آرڈرز کی ادائیگی کیسے کریں گے؟",
        "Who should be able to access the website?": "ویب سائٹ تک کس کو رسائی ہونی چاہیے؟",
        "Do you need different access levels for team members or admins?": "کیا ٹیم کے اراکین یا ایڈمنز کے لیے مختلف رسائی کی سطحیں درکار ہیں؟",
        "What kind of information or files will users need to save or upload?": "صارفین کو کس قسم کی معلومات یا فائلیں محفوظ یا اپ لوڈ کرنی ہوں گی؟",
        "How would you like customers to receive updates about their orders?": "گاہکوں کو ان کے آرڈرز کی تازہ معلومات کیسے ملنی چاہئیں؟",
        "Are there any existing tools or services you want this connected to?": "کیا کوئی موجودہ ٹولز یا سروسز ہیں جنہیں آپ اس سے جوڑنا چاہتے ہیں؟",
        "Will the platform handle sensitive personal, health, or financial information?": "کیا یہ پلیٹ فارم حساس ذاتی، صحت یا مالی معلومات سنبھالے گا؟",
        "Do you already have a website domain or hosting account?": "کیا آپ کے پاس پہلے سے ویب سائٹ ڈومین یا ہوسٹنگ اکاؤنٹ موجود ہے؟",
        "What visual style, color palette, or brand feel would you like for the design?": "ڈیزائن کے لیے آپ کس قسم کا بصری انداز یا رنگ پسند کریں گے؟",
        "Would you like to update items, prices, or content yourself through an admin dashboard?": "کیا آپ ایڈمن ڈیش بورڈ کے ذریعے آئٹمز، قیمتیں یا مواد خود اپ ڈیٹ کرنا چاہیں گے؟",
        "What is your target launch timeframe, and would you prefer to launch core features first?": "آپ کا ہدف لانچ وقت کیا ہے، اور کیا آپ پہلے بنیادی فیچرز لانچ کرنا پسند کریں گے؟",
    },
    "bn": {
        "How would you like customers to pay for their orders?": "গ্রাহকরা কীভাবে তাদের অর্ডারের পেমেন্ট করবেন?",
        "Who should be able to access the website?": "কারা ওয়েবসাইটটি ব্যবহার করতে পারবেন?",
        "Do you already have a website domain or hosting account?": "আপনার কি ইতিমধ্যে ডোমেইন বা হোস্টিং অ্যাকাউন্ট আছে?",
    },
    "mr": {
        "How would you like customers to pay for their orders?": "ग्राहक त्यांच्या ऑर्डरचे पेमेंट कसे करतील?",
        "Who should be able to access the website?": "वेबसाइटवर कोणाचा प्रवेश असावा?",
        "Do you already have a website domain or hosting account?": "तुमच्याकडे आधीपासून वेबसाइट डोमेन किंवा होस्टिंग खाते आहे का?",
    },
}

_ROADMAP_TITLES: dict[str, dict[str, str]] = {
    "hi": {
        "Project foundation and database": "प्रोजेक्ट नींव और डेटाबेस सेटअप",
        "Authentication and user management": "प्रमाणीकरण और उपयोगकर्ता प्रबंधन",
        "Core application features": "मुख्य एप्लिकेशन फीचर्स",
        "Payment and external integrations": "पेमेंट और बाहरी इंटीग्रेशन",
        "UI/UX implementation": "UI/UX और रिस्पॉन्सिव डिज़ाइन",
        "Testing, security and deployment": "टेस्टिंग, सुरक्षा और डिप्लॉयमेंट",
    },
    "te": {
        "Project foundation and database": "ప్రాజెక్ట్ పునాది మరియు డేటాబేస్ సెటప్",
        "Authentication and user management": "లాగిన్ మరియు యూజర్ మేనేజ్‌మెంట్",
        "Core application features": "ప్రధాన అప్లికేషన్ ఫీచర్లు",
        "Payment and external integrations": "పేమెంట్ మరియు బాహ్య ఇంటిగ్రేషన్లు",
        "UI/UX implementation": "UI/UX మరియు మొబైల్ డిజైన్",
        "Testing, security and deployment": "టెస్టింగ్, భద్రత మరియు డిప్లాయ్‌మెంట్",
    },
    "ta": {
        "Project foundation and database": "திட்ட அடித்தளம் மற்றும் தரவுத்தள அமைப்பு",
        "Authentication and user management": "அங்கீகாரம் மற்றும் பயனர் மேலாண்மை",
        "Core application features": "முக்கிய பயன்பாட்டு அம்சங்கள்",
        "Payment and external integrations": "கட்டணம் மற்றும் வெளிப்புற ஒருங்கிணைப்புகள்",
        "UI/UX implementation": "UI/UX மற்றும் பதிலளிக்கக்கூடிய வடிவமைப்பு",
        "Testing, security and deployment": "சோதனை, பாதுகாப்பு மற்றும் வரிசைப்படுத்தல்",
    },
    "ur": {
        "Project foundation and database": "پروجیکٹ کی بنیاد اور ڈیٹا بیس",
        "Authentication and user management": "تصدیق اور صارف کا انتظام",
        "Core application features": "بنیادی ایپلیکیشن فیچرز",
        "Payment and external integrations": "ادائیگی اور بیرونی انٹیگریشنز",
        "UI/UX implementation": "UI/UX اور ریسپانسیو ڈیزائن",
        "Testing, security and deployment": "ٹیسٹنگ، سیکیورٹی اور ڈیپلائمنٹ",
    },
}

_DELIVERABLE_TITLES: dict[str, dict[str, str]] = {
    "hi": {
        "Working Web Application": "कार्यशील वेब एप्लिकेशन",
        "Working Application": "कार्यशील एप्लिकेशन",
        "Responsive User Interface": "रिस्पॉन्सिव यूजर इंटरफेस (UI)",
        "Payment & External Integrations": "पेमेंट और बाहरी इंटीग्रेशन",
        "Admin & Content Management Interface": "एडमिन और कंटेंट प्रबंधन इंटरफेस",
        "Testing & Deployment Documentation": "टेस्टिंग और डिप्लॉयमेंट दस्तावेज़",
    },
    "te": {
        "Working Web Application": "పూర్తిగా పనిచేసే వెబ్ అప్లికేషన్",
        "Working Application": "పూర్తిగా పనిచేసే అప్లికేషన్",
        "Responsive User Interface": "మొబైల్-రెస్పాన్సివ్ UI",
        "Payment & External Integrations": "పేమెంట్ మరియు ఇంటిగ్రేషన్లు",
        "Admin & Content Management Interface": "అడ్మిన్ మరియు కంటెంట్ మేనేజ్‌మెంట్",
        "Testing & Deployment Documentation": "టెస్టింగ్ మరియు డిప్లాయ్‌మెంట్ డాక్యుమెంటేషన్",
    },
    "ta": {
        "Working Web Application": "முழுமையாக செயல்படும் இணைய பயன்பாடு",
        "Working Application": "முழுமையாக செயல்படும் பயன்பாடு",
        "Responsive User Interface": "பதிலளிக்கக்கூடிய பயனர் இடைமுகம் (UI)",
        "Payment & External Integrations": "கட்டணம் & வெளிப்புற ஒருங்கிணைப்புகள்",
        "Admin & Content Management Interface": "நிர்வாகம் & உள்ளடக்க மேலாண்மை இடைமுகம்",
        "Testing & Deployment Documentation": "சோதனை & வரிசைப்படுத்தல் ஆவணங்கள்",
    },
    "ur": {
        "Working Web Application": "مکمل ویب ایپلیکیشن",
        "Working Application": "مکمل ایپلیکیشن",
        "Responsive User Interface": "ریسپانسیو یوزر انٹرفیس",
        "Payment & External Integrations": "ادائیگی اور بیرونی انٹیگریشنز",
        "Admin & Content Management Interface": "ایڈمن اور مواد کا انتظام",
        "Testing & Deployment Documentation": "ٹیسٹنگ اور ڈیپلائمنٹ دستاویزات",
    },
}


def normalize_lang_code(lang: str | None) -> str:
    """Normalize a language tag (e.g., 'hi-IN' -> 'hi') and fall back to 'en'."""
    if not lang or not isinstance(lang, str):
        return "en"
    base = lang.strip().lower().split("-")[0].split("_")[0]
    if base == "en" or base in LANGUAGE_BY_CODE:
        return base
    return "en"


def localize_question_text(question_text: str, lang: str) -> str:
    """Return a localized clarification question when available, else English."""
    code = normalize_lang_code(lang)
    if code == "en":
        return question_text
    return _QUESTION_TEMPLATES.get(code, {}).get(question_text, question_text)


def localize_report_dict(report: dict[str, Any], lang: str) -> dict[str, Any]:
    """Localize standard roadmap and deliverable headings in an execution report."""
    code = normalize_lang_code(lang)
    if code == "en":
        return report

    title_map = _ROADMAP_TITLES.get(code, {})
    deliv_map = _DELIVERABLE_TITLES.get(code, {})

    for task in report.get("development_tasks") or []:
        t_title = task.get("title")
        if t_title in title_map:
            task["title"] = title_map[t_title]

    for deliv in report.get("deliverables") or []:
        d_title = deliv.get("deliverable")
        if d_title in deliv_map:
            deliv["deliverable"] = deliv_map[d_title]

    return report
