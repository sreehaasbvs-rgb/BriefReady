import re
from typing import Any

from app.nlp.indian_languages import LANGUAGE_BY_CODE

# Languages with verified deterministic semantic understanding (input normalization)
VERIFIED_SEMANTIC_INPUT_LANGUAGES: tuple[str, ...] = ("en", "hi", "te", "ta", "ur")

# Languages with verified deterministic output localization (requirements, questions, reports)
VERIFIED_OUTPUT_LANGUAGES: tuple[str, ...] = ("en", "hi", "te", "ta", "ur")

# Curated translations for backend-generated questions, deliverables, roadmap titles,
# requirement patterns, and report descriptions. Technical product names & acronyms
# (API, HTTPS, UI/UX, UPI, SMS, WhatsApp, etc.) are preserved in English.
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
        "Would you like to update content, items, or prices yourself through an admin dashboard?": "क्या आप एडमिन डैशबोर्ड के माध्यम से सामग्री, आइटम या कीमतें स्वयं अपडेट करना चाहेंगे?",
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
        "Would you like to update content, items, or prices yourself through an admin dashboard?": "అడ్మిన్ డ్యాష్‌బోర్డ్ ద్వారా కంటెంట్, అంశాలు లేదా ధరలను మీరే అప్‌డేట్ చేయాలనుకుంటున్నారా?",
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
        "Would you like to update content, items, or prices yourself through an admin dashboard?": "நிர்வாக டாஷ்போர்டு மூலம் உள்ளடக்கம், பொருட்கள் அல்லது விலைகளை நீங்களே புதுப்பிக்க விரும்புகிறீர்களா?",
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
        "Would you like to update content, items, or prices yourself through an admin dashboard?": "کیا آپ ایڈمن ڈیش بورڈ کے ذریعے مواد، آئٹمز یا قیمتیں خود اپ ڈیٹ کرنا چاہیں گے؟",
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
        "Domain-specific workflows": "डोमेन-विशिष्ट कार्यप्रवाह",
        "Payment and external integrations": "पेमेंट और बाहरी इंटीग्रेशन",
        "UI/UX implementation": "UI/UX और रिस्पॉन्सिव डिज़ाइन",
        "Testing, security and deployment": "टेस्टिंग, सुरक्षा और डिप्लॉयमेंट",
    },
    "te": {
        "Project foundation and database": "ప్రాజెక్ట్ పునాది మరియు డేటాబేస్ సెటప్",
        "Authentication and user management": "లాగిన్ మరియు యూజర్ మేనేజ్‌మెంట్",
        "Core application features": "ప్రధాన అప్లికేషన్ ఫీచర్లు",
        "Domain-specific workflows": "డొమైన్-ఆధారిత వర్క్‌ఫ్లోలు",
        "Payment and external integrations": "పేమెంట్ మరియు బాహ్య ఇంటిగ్రేషన్లు",
        "UI/UX implementation": "UI/UX మరియు మొబైల్ డిజైన్",
        "Testing, security and deployment": "టెస్టింగ్, భద్రత మరియు డిప్లాయ్‌మెంట్",
    },
    "ta": {
        "Project foundation and database": "திட்ட அடித்தளம் மற்றும் தரவுத்தள அமைப்பு",
        "Authentication and user management": "அங்கீகாரம் மற்றும் பயனர் மேலாண்மை",
        "Core application features": "முக்கிய பயன்பாட்டு அம்சங்கள்",
        "Domain-specific workflows": "துறை சார்ந்த பணிப்பாய்வுகள்",
        "Payment and external integrations": "கட்டணம் மற்றும் வெளிப்புற ஒருங்கிணைப்புகள்",
        "UI/UX implementation": "UI/UX மற்றும் பதிலளிக்கக்கூடிய வடிவமைப்பு",
        "Testing, security and deployment": "சோதனை, பாதுகாப்பு மற்றும் வரிசைப்படுத்தல்",
    },
    "ur": {
        "Project foundation and database": "پروجیکٹ کی بنیاد اور ڈیٹا بیس",
        "Authentication and user management": "تصدیق اور صارف کا انتظام",
        "Core application features": "بنیادی ایپلیکیشن فیچرز",
        "Domain-specific workflows": "ڈومین سے متعلق ورک فلو",
        "Payment and external integrations": "ادائیگی اور بیرونی انٹیگریشنز",
        "UI/UX implementation": "UI/UX اور ریسپانسیو ڈیزائن",
        "Testing, security and deployment": "ٹیسٹنگ، سیکیورٹی اور ڈیپلائمنٹ",
    },
}

_ROADMAP_BASE_DESCS: dict[str, dict[str, str]] = {
    "hi": {
        "Set up project structure, core data models, and environment configuration.": "प्रोजेक्ट संरचना, मुख्य डेटा मॉडल और एनवायरनमेंट कॉन्फ़िगरेशन सेटअप करें।",
        "Implement user access control, authentication flows, and role permissions.": "उपयोगकर्ता एक्सेस नियंत्रण, प्रमाणीकरण प्रवाह और भूमिका अनुमतियां लागू करें।",
        "Build primary user-facing and administrative workflows.": "मुख्य उपयोगकर्ता-उन्मुख और प्रशासनिक कार्यप्रवाह तैयार करें।",
        "Integrate payment methods, notification channels, and external services.": "पेमेंट विधियों, नोटिफिकेशन चैनलों और बाहरी सेवाओं को एकीकृत करें।",
        "Verify non-functional/security requirements, run end-to-end tests, and deploy.": "गैर-कार्यात्मक/सुरक्षा आवश्यकताओं की पुष्टि करें, एंड-टू-एंड परीक्षण चलाएं और डिप्लॉय करें।",
    },
    "te": {
        "Set up project structure, core data models, and environment configuration.": "ప్రాజెక్ట్ నిర్మాణం, ప్రధాన డేటా మోడళ్లు మరియు ఎన్విరాన్‌మెంట్ కాన్ఫిగరేషన్ సెటప్ చేయండి.",
        "Implement user access control, authentication flows, and role permissions.": "యూజర్ యాక్సెస్ నియంత్రణ, లాగిన్ విధానాలు మరియు రోల్ అనుమతులను అమలు చేయండి.",
        "Build primary user-facing and administrative workflows.": "ప్రధాన వినియోగదారు మరియు నిర్వహణ వర్క్‌ఫ్లోలను రూపొందించండి.",
        "Integrate payment methods, notification channels, and external services.": "చెల్లింపు పద్ధతులు, నోటిఫికేషన్ ఛానళ్లు మరియు బాహ్య సేవలను అనుసంధానించండి.",
        "Verify non-functional/security requirements, run end-to-end tests, and deploy.": "నాన్-ఫంక్షనల్/భద్రతా అవసరాలను ధృవీకరించి, ఎండ్-టు-ఎండ్ పరీక్షలు నిర్వహించి డిప్లాయ్ చేయండి.",
    },
    "ta": {
        "Set up project structure, core data models, and environment configuration.": "திட்ட அமைப்பு, தரவு மாதிரிகள் மற்றும் சூழல் உள்ளமைவை அமைக்கவும்.",
        "Implement user access control, authentication flows, and role permissions.": "பயனர் அணுகல் கட்டுப்பாடு, உள்நுழைவு மற்றும் பங்கு அனுமதிகளை செயல்படுத்தவும்.",
        "Build primary user-facing and administrative workflows.": "முக்கிய பயனர் மற்றும் நிர்வாகப் பணிப்பாய்வுகளை உருவாக்கவும்.",
        "Integrate payment methods, notification channels, and external services.": "கட்டண முறைகள், அறிவிப்பு சேனல்கள் மற்றும் வெளிப்புற சேவைகளை ஒருங்கிணைக்கவும்.",
        "Verify non-functional/security requirements, run end-to-end tests, and deploy.": "செயல்பாடற்ற/பாதுகாப்பு தேவைகளைச் சரிபார்த்து, சோதனைகளை இயக்கி வரிசைப்படுத்தவும்.",
    },
    "ur": {
        "Set up project structure, core data models, and environment configuration.": "پروجیکٹ کا ڈھانچہ، بنیادی ڈیٹا ماڈلز اور ماحول کی ترتیب قائم کریں۔",
        "Implement user access control, authentication flows, and role permissions.": "صارف تک رسائی کا کنٹرول، تصدیقی عمل اور رول اجازتیں نافذ کریں۔",
        "Build primary user-facing and administrative workflows.": "بنیادی صارف اور انتظامی ورک فلو تیار کریں۔",
        "Integrate payment methods, notification channels, and external services.": "ادائیگی کے طریقے، اطلاعاتی چینلز اور بیرونی سروسز کو ضم کریں۔",
        "Verify non-functional/security requirements, run end-to-end tests, and deploy.": "غیر فعالیتی/سیکیورٹی تقاضوں کی تصدیق کریں، ٹیسٹ چلائیں اور ڈیپلائے کریں۔",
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
        "Payment & External Integrations": "పేమెంట్ మరియు బాహ్య ఇంటిగ్రేషన్లు",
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

_DELIVERABLE_SCOPES: dict[str, dict[str, str]] = {
    "hi": {
        "Self-service management of items, pricing, and operational data": "आइटम, कीमतों और परिचालन डेटा का स्वयं-सेवा प्रबंधन",
        "Automated tests, environment configuration, and hosting/domain deployment guide": "स्वचालित परीक्षण, एनवायरनमेंट कॉन्फ़िगरेशन और होस्टिंग/डोमेन डिप्लॉयमेंट गाइड",
        "Automated tests and deployment verification checklist": "स्वचालित परीक्षण और डिप्लॉयमेंट सत्यापन चेकलिस्ट",
    },
    "te": {
        "Self-service management of items, pricing, and operational data": "అంశాలు, ధరలు మరియు నిర్వహణ డేటాను మీరే అప్‌డేట్ చేసే సదుపాయం",
        "Automated tests, environment configuration, and hosting/domain deployment guide": "ఆటోమేటెడ్ పరీక్షలు, ఎన్విరాన్‌మెంట్ కాన్ఫిగరేషన్ మరియు హోస్టింగ్/డొమైన్ డిప్లాయ్‌మెంట్ గైడ్",
        "Automated tests and deployment verification checklist": "ఆటోమేటెడ్ పరీక్షలు మరియు డిప్లాయ్‌మెంట్ ధృవీకరణ చెక్‌లిస్ట్",
    },
    "ta": {
        "Self-service management of items, pricing, and operational data": "பொருட்கள், விலைகள் மற்றும் செயல்பாட்டுத் தரவை நீங்களே நிர்வகிக்கும் வசதி",
        "Automated tests, environment configuration, and hosting/domain deployment guide": "தானியங்கி சோதனைகள், சூழல் உள்ளமைவு மற்றும் ஹோஸ்டிங்/டொமைன் வரிசைப்படுத்தல் வழிகாட்டி",
        "Automated tests and deployment verification checklist": "தானியங்கி சோதனைகள் மற்றும் வரிசைப்படுத்தல் சரிபார்ப்புப் பட்டியல்",
    },
    "ur": {
        "Self-service management of items, pricing, and operational data": "آئٹمز، قیمتوں اور آپریشنل ڈیٹا کا خودکار انتظام",
        "Automated tests, environment configuration, and hosting/domain deployment guide": "خودکار ٹیسٹ، ماحول کی ترتیب اور ہوسٹنگ/ڈومین ڈیپلائمنٹ گائیڈ",
        "Automated tests and deployment verification checklist": "خودکار ٹیسٹ اور ڈیپلائمنٹ تصدیقی چیک لسٹ",
    },
}

_PRIORITY_LABELS: dict[str, dict[str, str]] = {
    "hi": {"High": "उच्च", "Medium": "मध्यम", "Normal": "सामान्य", "Low": "निम्न"},
    "te": {"High": "అధికం", "Medium": "మధ్యస్థం", "Normal": "సాధారణం", "Low": "తక్కువ"},
    "ta": {"High": "உயர்", "Medium": "நடுத்தர", "Normal": "சாதாரண", "Low": "குறைந்த"},
    "ur": {"High": "زیادہ", "Medium": "درمیانی", "Normal": "عام", "Low": "کم"},
}

_REASON_TEMPLATES: dict[str, dict[str, str]] = {
    "hi": {
        "Client indicated this feature is deferred for later (not confirmed for initial scope).": "क्लाइंट ने इस फीचर को बाद के लिए टाला है (प्रारंभिक स्कोप में पुष्ट नहीं)।",
        "Derived from translated/normalized client input; normalized wording is not an exact client quotation.": "अनुवादित/सामान्यीकृत क्लाइंट संदेश से प्राप्त; सामान्यीकृत वाक्य मूल उद्धरण नहीं है।",
    },
    "te": {
        "Client indicated this feature is deferred for later (not confirmed for initial scope).": "క్లయింట్ ఈ ఫీచర్‌ను తర్వాత కోసం వాయిదా వేశారు (ప్రారంభ స్కోప్‌లో నిర్ధారించబడలేదు).",
        "Derived from translated/normalized client input; normalized wording is not an exact client quotation.": "అనువదించిన/సాధారణీకరించిన క్లయింట్ వాక్యం నుండి పొందబడింది; అసలు క్లయింట్ వాక్యం కాదు.",
    },
    "ta": {
        "Client indicated this feature is deferred for later (not confirmed for initial scope).": "வாடிக்கையாளர் இந்த அம்சத்தை பின்னர் சேர்க்க ஒத்திவைத்துள்ளார் (ஆரம்ப வரம்பில் உறுதிப்படுத்தப்படவில்லை).",
        "Derived from translated/normalized client input; normalized wording is not an exact client quotation.": "மொழிபெயர்க்கப்பட்ட வாடிக்கையாளர் உள்ளீட்டிலிருந்து பெறப்பட்டது; நேரடி மேற்கோள் அல்ல.",
    },
    "ur": {
        "Client indicated this feature is deferred for later (not confirmed for initial scope).": "کلائنٹ نے اس فیچر کو بعد کے لیے مؤخر کیا ہے (ابتدائی دائرہ کار میں شامل نہیں)۔",
        "Derived from translated/normalized client input; normalized wording is not an exact client quotation.": "ترجمہ شدہ کلائنٹ ان پٹ سے اخذ کردہ؛ اصل کلائنٹ بیان نہیں۔",
    },
}

_PHRASE_MAP: dict[str, dict[str, str]] = {
    "hi": {
        "login": "लॉगिन",
        "login feature": "लॉगिन फ़ीचर",
        "email": "ईमेल",
        "menu": "मेनू",
        "prices": "कीमतें",
        "location": "लोकेशन",
        "online ordering": "ऑनलाइन ऑर्डरिंग",
        "payment option": "पेमेंट विकल्प",
        "payment": "पेमेंट",
        "booking": "बुकिंग",
        "user profile": "यूज़र प्रोफ़ाइल",
        "chat feature": "चैट फ़ीचर",
        "analytics dashboard": "एनालिटिक्स डैशबोर्ड",
        "admin dashboard": "एडमिन डैशबोर्ड",
        "website": "वेबसाइट",
        "app": "ऐप",
        "system": "सिस्टम",
        "platform": "प्लेटफ़ॉर्म",
        "handmade jewelry online": "हस्तनिर्मित आभूषण ऑनलाइन",
        "handmade gifts": "हस्तनिर्मित उपहार",
        "both customers and administrators": "ग्राहक और प्रशासक दोनों",
        "registered users only": "केवल पंजीकृत उपयोगकर्ता",
        "anyone visiting": "कोई भी विज़िटर",
        "customers & admins": "ग्राहक और एडमिन",
        "multiple staff or admin roles": "एकाधिक स्टाफ या एडमिन भूमिकाएं",
        "single admin role": "एकल एडमिन भूमिका",
        "no separate roles needed": "अलग भूमिकाओं की आवश्यकता नहीं",
        "customer profiles, order or booking history": "ग्राहक प्रोफ़ाइल, ऑर्डर या बुकिंग इतिहास",
        "customer profiles": "ग्राहक प्रोफ़ाइल",
        "order or booking history": "ऑर्डर या बुकिंग इतिहास",
        "uploaded images or files": "अपलोड की गई छवियां या फ़ाइलें",
        "match my existing brand or logo": "मेरे मौजूदा ब्रांड या लोगो से मेल खाए",
        "modern and clean": "आधुनिक और स्वच्छ",
        "modern and nice": "आधुनिक और आकर्षक",
        "warm colors": "गर्म और आकर्षक रंग",
        "dark mode": "डार्क मोड",
        "minimalist": "मिनिमलिस्ट",
    },
    "te": {
        "login": "లాగిన్",
        "login feature": "లాగిన్ ఫీచర్",
        "email": "ఇమెయిల్",
        "menu": "మెనూ",
        "prices": "ధరలు",
        "location": "లొకేషన్",
        "online ordering": "ఆన్‌లైన్ ఆర్డరింగ్",
        "payment option": "పేమెంట్ ఆప్షన్",
        "payment": "పేమెంట్",
        "booking": "బుకింగ్",
        "user profile": "యూజర్ ప్రొఫైల్",
        "chat feature": "చాట్ ఫీచర్",
        "analytics dashboard": "అనలిటిక్స్ డ్యాష్‌బోర్డ్",
        "admin dashboard": "అడ్మిన్ డ్యాష్‌బోర్డ్",
        "website": "వెబ్‌సైట్",
        "app": "యాప్",
        "system": "సిస్టమ్",
        "platform": "ప్లాట్‌ఫారమ్",
        "handmade jewelry online": "హ్యాండ్‌మేడ్ ఆభరణాలను ఆన్‌లైన్‌లో",
        "handmade gifts": "హ్యాండ్‌మేడ్ బహుమతులు",
        "both customers and administrators": "కస్టమర్లు మరియు అడ్మినిస్ట్రేటర్లు ఇద్దరూ",
        "registered users only": "నమోదిత వినియోగదారులు మాత్రమే",
        "anyone visiting": "వెబ్‌సైట్‌కు వచ్చే ఎవరైనా",
        "customers & admins": "కస్టమర్లు & అడ్మిన్లు",
        "multiple staff or admin roles": "బహుళ సిబ్బంది లేదా అడ్మిన్ పాత్రలు",
        "single admin role": "ఒకే అడ్మిన్ పాత్ర",
        "no separate roles needed": "వేర్వేరు పాత్రలు అవసరం లేదు",
        "customer profiles, order or booking history": "కస్టమర్ ప్రొఫైల్స్, ఆర్డర్ లేదా బుకింగ్ చరిత్ర",
        "customer profiles": "కస్టమర్ ప్రొఫైల్స్",
        "order or booking history": "ఆర్డర్ లేదా బుకింగ్ చరిత్ర",
        "uploaded images or files": "అప్‌లోడ్ చేసిన చిత్రాలు లేదా ఫైళ్లు",
        "match my existing brand or logo": "నా ప్రస్తుత బ్రాండ్ లేదా లోగోకు సరిపోయేలా",
        "modern and clean": "ఆధునికంగా మరియు శుభ్రంగా",
        "modern and nice": "ఆధునికంగా మరియు ఆకర్షణీయంగా",
        "warm colors": "వెచ్చని రంగులు",
        "dark mode": "డార్క్ మోడ్",
        "minimalist": "మినిమలిస్ట్",
    },
    "ta": {
        "login": "உள்நுழைவு",
        "login feature": "உள்நுழைவு வசதி",
        "email": "மின்னஞ்சல்",
        "menu": "மெனு",
        "prices": "விலைகள்",
        "location": "இருப்பிடம்",
        "online ordering": "ஆன்லைன் ஆர்டர்",
        "payment option": "கட்டண விருப்பம்",
        "payment": "கட்டணம்",
        "booking": "முன்பதிவு",
        "user profile": "பயனர் சுயவிவரம்",
        "chat feature": "அரட்டை வசதி",
        "analytics dashboard": "பகுப்பாய்வு டாஷ்போர்டு",
        "admin dashboard": "நிர்வாக டாஷ்போர்டு",
        "website": "இணையதளம்",
        "app": "செயலி",
        "system": "கணினி",
        "platform": "தளம்",
        "handmade jewelry online": "கைவினை நகைகளை ஆன்லைனில்",
        "handmade gifts": "கைவினைப் பரிசுகள்",
        "both customers and administrators": "வாடிக்கையாளர்கள் மற்றும் நிர்வாகிகள் இருவரும்",
        "multiple staff or admin roles": "பல பணியாளர்கள் அல்லது நிர்வாகப் பொறுப்புகள்",
        "customer profiles, order or booking history": "வாடிக்கையாளர் சுயவிவரங்கள், ஆர்டர் அல்லது முன்பதிவு வரலாறு",
        "match my existing brand or logo": "எனது தற்போதைய பிராண்ட் அல்லது லோகோவிற்குப் பொருந்தும் வகையில்",
        "modern and clean": "நவீன மற்றும் தெளிவான",
        "modern and nice": "நவீன மற்றும் அழகான",
    },
    "ur": {
        "login": "لاگ ان",
        "login feature": "لاگ ان فیچر",
        "email": "ای میل",
        "menu": "مینو",
        "prices": "قیمتیں",
        "location": "لوکیشن",
        "online ordering": "آن لائن آرڈرنگ",
        "payment option": "ادائیگی کا آپشن",
        "payment": "ادائیگی",
        "booking": "بکنگ",
        "user profile": "صارف پروفائل",
        "chat feature": "چیٹ فیچر",
        "analytics dashboard": "اینالیٹکس ڈیش بورڈ",
        "admin dashboard": "ایڈمن ڈیش بورڈ",
        "website": "ویب سائٹ",
        "app": "ایپ",
        "system": "سسٹم",
        "platform": "پلیٹ فارم",
        "handmade jewelry online": "ہاتھ سے بنے زیورات آن لائن",
        "handmade gifts": "ہاتھ سے بنے تحائف",
        "both customers and administrators": "صارفین اور منتظمین دونوں",
        "multiple staff or admin roles": "متعدد عملے یا ایڈمن کردار",
        "customer profiles, order or booking history": "کسٹمر پروفائلز، آرڈر یا بکنگ کی تاریخ",
        "match my existing brand or logo": "میرے موجودہ برانڈ یا لوگو کے مطابق",
        "modern and clean": "جدید اور صاف ستھرا",
        "modern and nice": "جدید اور دلکش",
    },
}

_DIRECT_UI_MAP: dict[str, dict[str, str]] = {
    "hi": {
        "make it modern and nice.": "इसे आधुनिक और आकर्षक बनाएं।",
        "make it modern and nice": "इसे आधुनिक और आकर्षक बनाएं।",
        "match my existing brand or logo.": "मौजूदा ब्रांड या लोगो से मेल खाने वाला डिज़ाइन लागू करें।",
        "match my existing brand or logo": "मौजूदा ब्रांड या लोगो से मेल खाने वाला डिज़ाइन लागू करें।",
    },
    "te": {
        "make it modern and nice.": "దీనిని ఆధునికంగా మరియు ఆకర్షణీయంగా రూపొందించండి.",
        "make it modern and nice": "దీనిని ఆధునికంగా మరియు ఆకర్షణీయంగా రూపొందించండి.",
        "match my existing brand or logo.": "ప్రస్తుత బ్రాండ్ లేదా లోగోకు సరిపోయే డిజైన్‌ను వర్తింపజేయండి.",
        "match my existing brand or logo": "ప్రస్తుత బ్రాండ్ లేదా లోగోకు సరిపోయే డిజైన్‌ను వర్తింపజేయండి.",
    },
    "ta": {
        "make it modern and nice.": "இதை நவீனமாகவும் கவர்ச்சியாகவும் வடிவமைக்கவும்.",
        "make it modern and nice": "இதை நவீனமாகவும் கவர்ச்சியாகவும் வடிவமைக்கவும்.",
        "match my existing brand or logo.": "தற்போதைய பிராண்ட் அல்லது லோகோவிற்கு ஏற்ப வடிவமைக்கவும்.",
        "match my existing brand or logo": "தற்போதைய பிராண்ட் அல்லது லோகோவிற்கு ஏற்ப வடிவமைக்கவும்.",
    },
    "ur": {
        "make it modern and nice.": "اسے جدید اور دلکش بنائیں۔",
        "make it modern and nice": "اسے جدید اور دلکش بنائیں۔",
        "match my existing brand or logo.": "موجودہ برانڈ یا لوگو کے مطابق ڈیزائن لاگو کریں۔",
        "match my existing brand or logo": "موجودہ برانڈ یا لوگو کے مطابق ڈیزائن لاگو کریں۔",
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


def _translate_phrase_only(phrase: str, lang: str) -> str:
    """Translate a known whole noun/object phrase inside an already-translated sentence template."""
    key = phrase.strip().rstrip(".").lower()
    return _PHRASE_MAP.get(lang, {}).get(key, phrase.strip())


def localize_requirement_statement(statement: str, lang: str) -> str:
    """Translate complete canonical requirement sentences into the target output language.

    Never performs partial word substitution inside an untranslated English sentence.
    """
    code = normalize_lang_code(lang)
    if code == "en" or code not in VERIFIED_OUTPUT_LANGUAGES:
        return statement

    cleaned = statement.strip()
    direct_ui = _DIRECT_UI_MAP.get(code, {}).get(cleaned.lower())
    if direct_ui:
        return direct_ui

    # Handle merged clarification suffix like "Statement (Clarification)" cleanly
    suffix_note = ""
    m_paren = re.match(r"^(.+?)\s*\(([^()]+)\)\.?$", cleaned)
    if m_paren and not cleaned.lower().startswith(("deferred scope", "out of scope")):
        cleaned = m_paren.group(1).strip()
        inner = _translate_phrase_only(m_paren.group(2), code)
        suffix_note = f" ({inner})"

    # 1. "The <container> must support <feature>."
    m_support = re.match(r"^The\s+(.+?)\s+must\s+support\s+(.+?)\.?$", cleaned, re.IGNORECASE)
    if m_support:
        container = _translate_phrase_only(m_support.group(1), code)
        feature = _translate_phrase_only(m_support.group(2), code)
        templates = {
            "hi": f"{container} में {feature} का समर्थन होना चाहिए।",
            "te": f"{container} లో {feature} సదుపాయం ఉండాలి.",
            "ta": f"{container} இல் {feature} வசதி இருக்க வேண்டும்.",
            "ur": f"{container} میں {feature} کی سہولت ہونی چاہیے۔",
        }
        return templates[code] + suffix_note

    # 2. "Users/Customers must register with <method>."
    m_reg = re.match(r"^(?:Users|Customers)\s+must\s+register\s+with\s+(.+?)\.?$", cleaned, re.IGNORECASE)
    if m_reg:
        method = _translate_phrase_only(m_reg.group(1), code)
        templates = {
            "hi": f"उपयोगकर्ताओं को {method} के माध्यम से पंजीकरण करना होगा।",
            "te": f"వినియోగదారులు {method} ద్వారా నమోదు చేసుకోవాలి.",
            "ta": f"பயனர்கள் {method} மூலம் பதிவு செய்ய வேண்டும்.",
            "ur": f"صارفین کو {method} کے ذریعے رجسٹر ہونا چاہیے۔",
        }
        return templates[code] + suffix_note

    # 3. "Users/Customers must be able to view <feature>."
    m_view = re.match(r"^(?:Users|Customers)\s+must\s+be\s+able\s+to\s+view\s+(.+?)\.?$", cleaned, re.IGNORECASE)
    if m_view:
        feature = _translate_phrase_only(m_view.group(1), code)
        templates = {
            "hi": f"उपयोगकर्ता {feature} देख सकें।",
            "te": f"వినియోగదారులు {feature} ను చూడగలగాలి.",
            "ta": f"பயனர்கள் {feature} ஐப் பார்க்க முடிய வேண்டும்.",
            "ur": f"صارفین {feature} دیکھ سکیں۔",
        }
        return templates[code] + suffix_note

    # 4. "The system must send <feature>." / "Send customer notifications via <channels>"
    m_send = re.match(r"^(?:The\s+system\s+must\s+send|Send\s+customer\s+notifications\s+via)\s+(.+?)\.?$", cleaned, re.IGNORECASE)
    if m_send:
        channels = _translate_phrase_only(m_send.group(1), code)
        templates = {
            "hi": f"सिस्टम को {channels} के माध्यम से ग्राहकों को सूचनाएं भेजनी चाहिए।",
            "te": f"{channels} ద్వారా కస్టమర్లకు నోటిఫికేషన్లు పంపాలి.",
            "ta": f"{channels} வழியாக வாடிக்கையாளர்களுக்கு அறிவிப்புகளை அனுப்ப வேண்டும்.",
            "ur": f"سسٹم کو {channels} کے ذریعے صارفین کو اطلاعات بھیجنی چاہئیں۔",
        }
        return templates[code] + suffix_note

    # 5. "Support customer payments via <methods>"
    m_pay = re.match(r"^Support\s+customer\s+payments\s+via\s+(.+?)\.?$", cleaned, re.IGNORECASE)
    if m_pay:
        methods = m_pay.group(1).strip()
        templates = {
            "hi": f"{methods} के माध्यम से ग्राहक भुगतान का समर्थन करें।",
            "te": f"{methods} ద్వారా కస్టమర్ చెల్లింపులకు మద్దతు ఇవ్వాలి.",
            "ta": f"{methods} வழியாக வாடிக்கையாளர் கட்டணங்களை ஆதரிக்கவும்.",
            "ur": f"{methods} کے ذریعے کسٹمر ادائیگیوں کی سہولت فراہم کریں۔",
        }
        return templates[code] + suffix_note

    # 6. "Configure user access model: <details>"
    m_acc = re.match(r"^Configure\s+user\s+access\s+model:\s*(.+?)\.?$", cleaned, re.IGNORECASE)
    if m_acc:
        details = _translate_phrase_only(m_acc.group(1), code)
        templates = {
            "hi": f"उपयोगकर्ता एक्सेस मॉडल कॉन्फ़िगर करें: {details}।",
            "te": f"వినియోగదారు యాక్సెస్ విధానాన్ని కాన్ఫిగర్ చేయండి: {details}.",
            "ta": f"பயனர் அணுகல் மாதிரியை அமைக்கவும்: {details}.",
            "ur": f"صارف تک رسائی کا ماڈل ترتیب دیں: {details}۔",
        }
        return templates[code] + suffix_note

    # 7. "Implement role and permission levels: <details>"
    m_role = re.match(r"^Implement\s+role\s+and\s+permission\s+levels:\s*(.+?)\.?$", cleaned, re.IGNORECASE)
    if m_role:
        details = _translate_phrase_only(m_role.group(1), code)
        templates = {
            "hi": f"भूमिका और अनुमति स्तर लागू करें: {details}।",
            "te": f"పాత్రలు మరియు అనుమతుల స్థాయిలను అమలు చేయండి: {details}.",
            "ta": f"பங்கு மற்றும் அனுமதி நிலைகளை செயல்படுத்தவும்: {details}.",
            "ur": f"کردار اور اجازت کی سطحیں نافذ کریں: {details}۔",
        }
        return templates[code] + suffix_note

    # 8. "Support saving and storing: <details>"
    m_save = re.match(r"^Support\s+saving\s+and\s+storing:\s*(.+?)\.?$", cleaned, re.IGNORECASE)
    if m_save:
        details = _translate_phrase_only(m_save.group(1), code)
        templates = {
            "hi": f"डेटा सहेजने और संग्रहीत करने की सुविधा: {details}।",
            "te": f"సేవ్ చేయడం మరియు నిల్వ చేయడానికి మద్దతు: {details}.",
            "ta": f"சேமித்தல் மற்றும் சேகரிப்பு ஆதரவு: {details}.",
            "ur": f"محفوظ کرنے اور ذخیرہ کرنے کی سہولت: {details}۔",
        }
        return templates[code] + suffix_note

    # 9. "Apply visual design direction: <details>"
    m_ui = re.match(r"^Apply\s+visual\s+design\s+direction:\s*(.+?)\.?$", cleaned, re.IGNORECASE)
    if m_ui:
        details = _translate_phrase_only(m_ui.group(1), code)
        templates = {
            "hi": f"विज़ुअल डिज़ाइन दिशा लागू करें: {details}।",
            "te": f"విజువల్ డిజైన్ శైలిని వర్తింపజేయండి: {details}.",
            "ta": f"காட்சி வடிவமைப்பு பாணியைப் பயன்படுத்தவும்: {details}.",
            "ur": f"بصری ڈیزائن کی سمت لاگو کریں: {details}۔",
        }
        return templates[code] + suffix_note

    # 10. "The platform must maintain <target>." (e.g., 99.9% uptime)
    m_maint = re.match(r"^The\s+(?:platform|system|website|app)\s+must\s+maintain\s+(.+?)\.?$", cleaned, re.IGNORECASE)
    if m_maint:
        target = m_maint.group(1).strip()
        templates = {
            "hi": f"प्लेटफ़ॉर्म को {target} बनाए रखना होगा।",
            "te": f"ప్లాట్‌ఫారమ్ {target} ను కొనసాగించాలి.",
            "ta": f"தளம் {target} ஐப் பராமரிக்க வேண்டும்.",
            "ur": f"پلیٹ فارم کو {target} برقرار رکھنا ہوگا۔",
        }
        return templates[code] + suffix_note

    # 11. "Build an e-commerce store to sell <items>." / "Build an online store to sell <items>."
    m_store = re.match(r"^Build\s+an?\s+(?:e-?commerce|online)\s+store\s+to\s+sell\s+(.+?)\.?$", cleaned, re.IGNORECASE)
    if m_store:
        items = _translate_phrase_only(m_store.group(1), code)
        templates = {
            "hi": f"{items} बेचने के लिए एक ऑनलाइन ई-कॉमर्स स्टोर बनाएं।",
            "te": f"{items} విక్రయించడానికి ఆన్‌లైన్ ఈ-కామర్స్ స్టోర్‌ను నిర్మించండి.",
            "ta": f"{items} விற்பனை செய்ய ஆன்லைன் மின்-வணிக தளத்தை உருவாக்கவும்.",
            "ur": f"{items} فروخت کرنے کے لیے آن لائن ای کامرس اسٹور بنائیں۔",
        }
        return templates[code] + suffix_note

    # 12. "The system must not include <feature>."
    m_not = re.match(r"^The\s+system\s+must\s+not\s+include\s+(.+?)\.?$", cleaned, re.IGNORECASE)
    if m_not:
        feature = _translate_phrase_only(m_not.group(1), code)
        templates = {
            "hi": f"सिस्टम में {feature} शामिल नहीं होना चाहिए।",
            "te": f"సిస్టమ్‌లో {feature} ఉండకూడదు.",
            "ta": f"கணினியில் {feature} இருக்கக்கூடாது.",
            "ur": f"سسٹم میں {feature} شامل نہیں ہونا چاہیے۔",
        }
        return templates[code] + suffix_note

    # 13. "Deferred scope (not confirmed for initial release): <feature>."
    m_def = re.match(r"^Deferred\s+scope\s+\(not\s+confirmed\s+for\s+initial\s+release\):\s*(.+?)\.?$", cleaned, re.IGNORECASE)
    if m_def:
        feature = _translate_phrase_only(m_def.group(1), code)
        templates = {
            "hi": f"स्थगित स्कोप (प्रारंभिक रिलीज़ के लिए पुष्ट नहीं): {feature}।",
            "te": f"వాయిదా వేయబడినది (ప్రారంభ విడుదలలో నిర్ధారించబడలేదు): {feature}.",
            "ta": f"ஒத்திவைக்கப்பட்ட வரம்பு (ஆரம்ப வெளியீட்டில் உறுதிப்படுத்தப்படவில்லை): {feature}.",
            "ur": f"مؤخر شدہ دائرہ کار (ابتدائی ریلیز میں شامل نہیں): {feature}۔",
        }
        return templates[code] + suffix_note

    # 14. "Out of scope (client confirmed not required): <topic>"
    m_out = re.match(r"^Out\s+of\s+scope\s+\(client\s+confirmed\s+not\s+required\):\s*(.+?)\.?$", cleaned, re.IGNORECASE)
    if m_out:
        topic = _translate_phrase_only(m_out.group(1), code)
        templates = {
            "hi": f"स्कोप से बाहर (क्लाइंट द्वारा आवश्यक नहीं): {topic}।",
            "te": f"పరిధి వెలుపల (క్లయింట్ అవసరం లేదని నిర్ధారించారు): {topic}.",
            "ta": f"வரம்பிற்கு அப்பாற்பட்டது (தேவையில்லை என உறுதிப்படுத்தப்பட்டது): {topic}.",
            "ur": f"دائرہ کار سے باہر (کلائنٹ کے مطابق غیر ضروری): {topic}۔",
        }
        return templates[code] + suffix_note

    # 15. Infrastructure, timeline, integration & security canonical templates
    m_infra = re.match(r"^Deployment\s+and\s+hosting\s+configuration:\s*(.+?)\.?$", cleaned, re.IGNORECASE)
    if m_infra:
        det = m_infra.group(1).strip()
        templates = {
            "hi": f"डिप्लॉयमेंट और होस्टिंग कॉन्फ़िगरेशन: {det}।",
            "te": f"డిప్లాయ్‌మెంట్ మరియు హోస్టింగ్ కాన్ఫిగరేషన్: {det}.",
            "ta": f"வரிசைப்படுத்தல் மற்றும் ஹோஸ்டிங் உள்ளமைவு: {det}.",
            "ur": f"ڈیپلائمنٹ اور ہوسٹنگ ترتیب: {det}۔",
        }
        return templates[code] + suffix_note

    m_time = re.match(r"^Launch\s+timeline\s+and\s+scope\s+priority:\s*(.+?)\.?$", cleaned, re.IGNORECASE)
    if m_time:
        det = m_time.group(1).strip()
        templates = {
            "hi": f"लॉन्च समयसीमा और स्कोप प्राथमिकता: {det}।",
            "te": f"లాంచ్ సమయపాలన మరియు స్కోప్ ప్రాధాన్యత: {det}.",
            "ta": f"வெளியீட்டு கால அளவு மற்றும் முன்னுரிமை: {det}.",
            "ur": f"لانچ ٹائم لائن اور دائرہ کار کی ترجیح: {det}۔",
        }
        return templates[code] + suffix_note

    if cleaned.lower().startswith("use client's existing domain and hosting setup"):
        templates = {
            "hi": "क्लाइंट के मौजूदा डोमेन और होस्टिंग सेटअप का उपयोग करें।",
            "te": "క్లయింట్ యొక్క ప్రస్తుత డొమైన్ మరియు హోస్టింగ్ సెటప్‌ను ఉపయోగించండి.",
            "ta": "வாடிக்கையாளரின் தற்போதைய டொமைன் மற்றும் ஹோஸ்டிங் அமைப்பைப் பயன்படுத்தவும்.",
            "ur": "کلائنٹ کا موجودہ ڈومین اور ہوسٹنگ سیٹ اپ استعمال کریں۔",
        }
        return templates[code] + suffix_note

    if cleaned.lower().startswith("provision domain registration and web hosting setup"):
        templates = {
            "hi": "डोमेन पंजीकरण और वेब होस्टिंग सेटअप की व्यवस्था करें।",
            "te": "డొమైన్ రిజిస్ట్రేషన్ మరియు వెబ్ హోస్టింగ్ సెటప్‌ను ఏర్పాటు చేయండి.",
            "ta": "டொமைன் பதிவு மற்றும் வெబ్ ஹோஸ்டிங் அமைப்பை ஏற்படுத்தவும்.",
            "ur": "ڈومین رجسٹریشن اور ویب ہوسٹنگ سیٹ اپ فراہم کریں۔",
        }
        return templates[code] + suffix_note

    if cleaned.lower().startswith("enforce data protection, encryption"):
        templates = {
            "hi": "संवेदनशील डेटा के लिए डेटा सुरक्षा, एन्क्रिप्शन और गोपनीयता उपाय लागू करें।",
            "te": "సున్నితమైన డేటా కోసం డేటా రక్షణ, ఎన్‌క్రిప్షన్ మరియు గోప్యతా భద్రతలను అమలు చేయండి.",
            "ta": "முக்கிய தரவுகளுக்கு தரவுப் பாதுகாப்பு, குறியாக்கம் மற்றும் தனியுரிமை பாதுகாப்பை செயல்படுத்தவும்.",
            "ur": "حساس ڈیٹا کے لیے ڈیٹا پروٹیکشن، انکرپشن اور پرائیویسی تحفظات نافذ کریں۔",
        }
        return templates[code] + suffix_note

    if cleaned.lower().startswith("provide an admin dashboard for self-service"):
        templates = {
            "hi": "स्वयं-सेवा सामग्री और कैटलॉग अपडेट के लिए एडमिन डैशबोर्ड प्रदान करें।",
            "te": "స్వీయ-సేవ కంటెంట్ మరియు కేటలాగ్ అప్‌డేట్ల కోసం అడ్మిన్ డ్యాష్‌బోర్డ్ అందించండి.",
            "ta": "சுய-சேவை உள்ளடக்கம் மற்றும் பட்டியல் புதுப்பிப்புகளுக்கு நிர்வாக டாஷ்போர்டு வழங்கவும்.",
            "ur": "خودکار مواد اور کیٹلاگ اپڈیٹس کے لیے ایڈمن ڈیش بورڈ فراہم کریں۔",
        }
        return templates[code] + suffix_note

    # Preserve full original English sentence cleanly rather than mixing languages
    return statement


def _localize_integration_statement(statement: str, lang: str) -> str:
    m_pay = re.match(r"^Payment method support \((.+)\)$", statement)
    if m_pay:
        method = m_pay.group(1)
        templates = {
            "hi": f"पेमेंट विधि समर्थन ({method})",
            "te": f"చెల్లింపు పద్ధతి మద్దతు ({method})",
            "ta": f"கட்டண முறை ஆதரவு ({method})",
            "ur": f"ادائیگی کے طریقے کی سہولت ({method})",
        }
        return templates.get(lang, statement)

    m_gw = re.match(r"^Payment gateway integration \((.+)\)$", statement)
    if m_gw:
        gw = m_gw.group(1)
        templates = {
            "hi": f"पेमेंट गेटवे एकीकरण ({gw})",
            "te": f"పేమెంట్ గేట్‌వే ఇంటిగ్రేషన్ ({gw})",
            "ta": f"கட்டண நுழைவாயில் ஒருங்கிணைப்பு ({gw})",
            "ur": f"ادائیگی گیٹ وے انٹیگریشن ({gw})",
        }
        return templates.get(lang, statement)

    m_msg = re.match(r"^Messaging/notification channel integration \((.+)\)$", statement)
    if m_msg:
        ch = m_msg.group(1)
        templates = {
            "hi": f"संदेश/नोटिफिकेशन चैनल एकीकरण ({ch})",
            "te": f"మెసేజింగ్/నోటిఫికేషన్ ఛానల్ ఇంటిగ్రేషన్ ({ch})",
            "ta": f"செய்தி/அறிவிப்பு சேனல் ஒருங்கிணைப்பு ({ch})",
            "ur": f"پیغام رسانی/اطلاعاتی چینل انٹیگریشن ({ch})",
        }
        return templates.get(lang, statement)

    return localize_requirement_statement(statement, lang)


def _localize_overview_summary(summary: str, lang: str) -> str:
    if lang not in VERIFIED_OUTPUT_LANGUAGES or lang == "en":
        return summary
    m = re.search(
        r"Confirmed scope covers ([^.]+)\.\s*(?:(\d+) decision\(s\) remain pending client confirmation\.|(All tracked client decisions are confirmed\.))",
        summary,
    )
    if not m:
        return summary
    lead_raw = summary[: m.start()].strip()
    lead_loc = ""
    if lead_raw:
        m_proj = re.match(r"^([^:]{1,120}:\s*)(.+)$", lead_raw)
        if m_proj:
            lead_loc = m_proj.group(1) + localize_requirement_statement(m_proj.group(2), lang)
        else:
            lead_loc = localize_requirement_statement(lead_raw, lang)

    pending_num = m.group(2)
    if lang == "te":
        tail = (
            f"నిర్ధారించబడిన పరిధిలో ముఖ్య అవసరాలు చేర్చబడ్డాయి. {pending_num} నిర్ణయం(లు) క్లయింట్ నిర్ధారణ కోసం పెండింగ్‌లో ఉన్నాయి."
            if pending_num
            else "నిర్ధారించబడిన పరిధిలో ముఖ్య అవసరాలు చేర్చబడ్డాయి. ట్రాక్ చేసిన అన్ని క్లయింట్ నిర్ణయాలు నిర్ధారించబడ్డాయి."
        )
    elif lang == "hi":
        tail = (
            f"पुष्ट किए गए स्कोप में मुख्य आवश्यकताएं शामिल हैं। {pending_num} निर्णय क्लाइंट की पुष्टि के लिए लंबित हैं।"
            if pending_num
            else "पुष्ट किए गए स्कोप में मुख्य आवश्यकताएं शामिल हैं। सभी क्लाइंट निर्णय पुष्ट हो चुके हैं।"
        )
    elif lang == "ta":
        tail = (
            f"உறுதிப்படுத்தப்பட்ட வரம்பில் முக்கிய தேவைகள் உள்ளன. {pending_num} முடிவு(கள்) வாடிக்கையாளர் உறுதிப்படுத்தலுக்காக நிலுவையில் உள்ளன."
            if pending_num
            else "உறுதிப்படுத்தப்பட்ட வரம்பில் முக்கிய தேவைகள் உள்ளன. அனைத்து முடிவுகளும் உறுதிப்படுத்தப்பட்டுள்ளன."
        )
    else:
        tail = (
            f"تصدیق شدہ دائرہ کار میں بنیادی تقاضے شامل ہیں۔ {pending_num} فیصلہ(فیصلے) کلائنٹ کی تصدیق کے منتظر ہیں۔"
            if pending_num
            else "تصدیق شدہ دائرہ کار میں بنیادی تقاضے شامل ہیں۔ تمام کلائنٹ فیصلوں کی تصدیق ہو چکی ہے۔"
        )
    return f"{lead_loc} {tail}".strip()


def localize_validation_reason(reason: str, lang: str) -> str:
    code = normalize_lang_code(lang)
    if code == "en":
        return reason
    return _REASON_TEMPLATES.get(code, {}).get(reason, reason)


def localize_question_text(question_text: str, lang: str) -> str:
    """Return a localized clarification question when available, else English."""
    code = normalize_lang_code(lang)
    if code == "en":
        return question_text
    return _QUESTION_TEMPLATES.get(code, {}).get(question_text, question_text)


def localize_priority(priority: str, lang: str) -> str:
    code = normalize_lang_code(lang)
    if code == "en":
        return priority
    return _PRIORITY_LABELS.get(code, {}).get(priority, priority)


def _localize_deliverable_scope(scope: str, lang: str) -> str:
    direct = _DELIVERABLE_SCOPES.get(lang, {}).get(scope)
    if direct:
        return direct
    m_func = re.match(r"^Implements (\d+) confirmed functional requirement\(s\)$", scope)
    if m_func:
        n = m_func.group(1)
        return {
            "hi": f"{n} पुष्ट कार्यात्मक आवश्यकता(ओं) को लागू करता है",
            "te": f"{n} నిర్ధారించబడిన ఫంక్షనల్ అవసరం(ల)ను అమలు చేస్తుంది",
            "ta": f"{n} உறுதிப்படுத்தப்பட்ட செயல்பாட்டுத் தேவை(களை) செயல்படுத்துகிறது",
            "ur": f"{n} تصدیق شدہ فعالیتی تقاضوں کو نافذ کرتا ہے",
        }.get(lang, scope)
    m_ui = re.match(r"^(\d+) confirmed UI/UX and responsiveness specification\(s\)$", scope)
    if m_ui:
        n = m_ui.group(1)
        return {
            "hi": f"{n} पुष्ट UI/UX और रिस्पॉन्सिव विनिर्देश",
            "te": f"{n} నిర్ధారించబడిన UI/UX మరియు మొబైల్ డిజైన్ వివరాలు",
            "ta": f"{n} உறுதிப்படுத்தப்பட்ட UI/UX மற்றும் பதிலளிக்கக்கூடிய விவரக்குறிப்புகள்",
            "ur": f"{n} تصدیق شدہ UI/UX اور ریسپانسیو تفصیلات",
        }.get(lang, scope)
    m_int = re.match(r"^(\d+) confirmed payment/integration module\(s\)$", scope)
    if m_int:
        n = m_int.group(1)
        return {
            "hi": f"{n} पुष्ट पेमेंट/एकीकरण मॉड्यूल",
            "te": f"{n} నిర్ధారించబడిన పేమెంట్/ఇంటిగ్రేషన్ మాడ్యూల్(లు)",
            "ta": f"{n} உறுதிப்படுத்தப்பட்ட கட்டணம்/ஒருங்கிணைப்பு தொகுதி(கள்)",
            "ur": f"{n} تصدیق شدہ ادائیگی/انٹیگریشن ماڈیولز",
        }.get(lang, scope)
    return scope


def _localize_task_description(desc: str, lang: str) -> str:
    base_desc_map = _ROADMAP_BASE_DESCS.get(lang, {})
    if desc in base_desc_map:
        return base_desc_map[desc]

    # T-02 / T-03 / T-04 style: "<base_desc> (<item1>; <item2>)"
    m_paren = re.match(r"^(.+?)\s*\((.+)\)$", desc)
    if m_paren and m_paren.group(1).strip() in base_desc_map:
        base_loc = base_desc_map[m_paren.group(1).strip()]
        rel_items = [
            localize_requirement_statement(x.strip(), lang)
            for x in m_paren.group(2).split(";")
            if x.strip()
        ]
        return f"{base_loc} ({'; '.join(rel_items)})"

    # UI/UX task: "Implement confirmed visual styling and responsive layouts (N specification(s))."
    m_ui_task = re.match(
        r"^Implement confirmed visual styling and responsive layouts \((\d+) specification\(s\)\)\.$",
        desc,
    )
    if m_ui_task:
        n = m_ui_task.group(1)
        return {
            "hi": f"पुष्ट विज़ुअल स्टाइलिंग और रिस्पॉन्सिव लेआउट लागू करें ({n} विनिर्देश)।",
            "te": f"నిర్ధారించబడిన విజువల్ శైలి మరియు మొబైల్-రెస్పాన్సివ్ లేఅవుట్‌లను అమలు చేయండి ({n} వివరాలు).",
            "ta": f"உறுதிப்படுத்தப்பட்ட காட்சி வடிவமைப்பு மற்றும் பதிலளிக்கக்கூடிய தளவமைப்புகளை செயல்படுத்தவும் ({n} விவரங்கள்).",
            "ur": f"تصدیق شدہ بصری انداز اور ریسپانسیو لے آؤٹ نافذ کریں ({n} تفصیلات)۔",
        }.get(lang, desc)

    # T-05 Verification & Deployment with infrastructure details
    m_ver_infra = re.match(
        r"^Verify (\d+) non-functional/security requirement\(s\), configure infrastructure \((.+)\), and run end-to-end tests\.$",
        desc,
    )
    if m_ver_infra:
        n = m_ver_infra.group(1)
        infra_items = [
            localize_requirement_statement(x.strip(), lang)
            for x in m_ver_infra.group(2).split(";")
            if x.strip()
        ]
        infra_joined = "; ".join(infra_items)
        return {
            "hi": f"{n} गैर-कार्यात्मक/सुरक्षा आवश्यकताओं की पुष्टि करें, इंफ्रास्ट्रक्चर ({infra_joined}) कॉन्फ़िगर करें, और एंड-टू-एंड परीक्षण चलाएं।",
            "te": f"{n} నాన్-ఫంక్షనల్/భద్రతా అవసరాలను ధృవీకరించండి, ఇన్‌ఫ్రాస్ట్రక్చర్ ({infra_joined}) ను కాన్ఫిగర్ చేయండి మరియు ఎండ్-టు-ఎండ్ పరీక్షలు నిర్వహించండి.",
            "ta": f"{n} செயல்பாடற்ற/பாதுகாப்பு தேவைகளைச் சரிபார்த்து, உள்கட்டமைப்பை ({infra_joined}) அமைத்து, முழுமையான சோதனைகளை இயக்கவும்.",
            "ur": f"{n} غیر فعالیتی/سیکیورٹی تقاضوں کی تصدیق کریں، انفراسٹرکچر ({infra_joined}) ترتیب دیں اور مکمل ٹیسٹ چلائیں۔",
        }.get(lang, desc)

    # Domain-specific remaining features
    m_rem = re.match(r"^Implement remaining confirmed features:\s*(.+)\.$", desc)
    if m_rem:
        rel_items = [
            localize_requirement_statement(x.strip(), lang)
            for x in m_rem.group(1).split(";")
            if x.strip()
        ]
        joined = "; ".join(rel_items)
        return {
            "hi": f"शेष पुष्ट फीचर्स लागू करें: {joined}।",
            "te": f"మిగిలిన నిర్ధారించబడిన ఫీచర్లను అమలు చేయండి: {joined}.",
            "ta": f"மீதமுள்ள உறுதிப்படுத்தப்பட்ட அம்சங்களை செயல்படுத்தவும்: {joined}.",
            "ur": f"باقی تصدیق شدہ فیچرز نافذ کریں: {joined}۔",
        }.get(lang, desc)

    return desc


def localize_report_dict(report: dict[str, Any], lang: str) -> dict[str, Any]:
    """Localize report sections, requirements, deliverables, roadmap, and pending decisions.

    Original evidence strings, IDs, dependencies, and ordering are preserved verbatim.
    """
    code = normalize_lang_code(lang)
    if code == "en" or code not in VERIFIED_OUTPUT_LANGUAGES:
        return report

    title_map = _ROADMAP_TITLES.get(code, {})
    deliv_map = _DELIVERABLE_TITLES.get(code, {})

    overview = report.get("project_overview")
    if isinstance(overview, dict) and overview.get("summary"):
        overview["summary"] = _localize_overview_summary(overview["summary"], code)

    for req in report.get("functional_requirements") or []:
        if req.get("statement"):
            req["statement"] = localize_requirement_statement(req["statement"], code)

    for feat in report.get("features_to_implement") or []:
        if feat.get("feature"):
            feat["feature"] = localize_requirement_statement(feat["feature"], code)

    for ui in report.get("ui_and_design_requirements") or []:
        if ui.get("requirement"):
            ui["requirement"] = localize_requirement_statement(ui["requirement"], code)

    tech = report.get("technical_requirements") or {}
    for item in tech.get("integrations_and_data") or []:
        if item.get("statement"):
            item["statement"] = _localize_integration_statement(item["statement"], code)
    for key in (
        "non_functional_requirements",
        "performance_and_reliability",
        "security_requirements",
        "infrastructure_and_deployment",
    ):
        for item in tech.get(key) or []:
            if item.get("statement"):
                item["statement"] = localize_requirement_statement(item["statement"], code)

    for task in report.get("development_tasks") or []:
        t_title = task.get("title")
        if t_title in title_map:
            task["title"] = title_map[t_title]
        if task.get("priority"):
            task["priority"] = localize_priority(task["priority"], code)
        if task.get("description"):
            task["description"] = _localize_task_description(task["description"], code)

    for deliv in report.get("deliverables") or []:
        d_title = deliv.get("deliverable")
        if d_title in deliv_map:
            deliv["deliverable"] = deliv_map[d_title]
        if deliv.get("scope"):
            deliv["scope"] = _localize_deliverable_scope(deliv["scope"], code)

    for con in report.get("dependencies_and_constraints") or []:
        if con.get("description"):
            con["description"] = localize_requirement_statement(con["description"], code)

    unresolved = report.get("unresolved_decisions") or {}
    for q in unresolved.get("unanswered_questions") or []:
        if q.get("question"):
            q["question"] = localize_question_text(q["question"], code)
        if q.get("statement"):
            q["statement"] = localize_question_text(q["statement"], code)
    for m in unresolved.get("missing_decisions") or []:
        if m.get("suggested_question"):
            m["suggested_question"] = localize_question_text(m["suggested_question"], code)

    return report
