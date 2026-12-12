import re
from dataclasses import dataclass, field


@dataclass(frozen=True)
class LanguageSpec:
    """Declarative language profile for script detection and requirement normalization."""

    code: str
    name: str
    script_family: str
    script_pattern: re.Pattern[str] | None = None
    native_markers: tuple[str, ...] = ()
    roman_markers: tuple[str, ...] = ()
    locative_markers: tuple[str, ...] = ()
    require_phrases: tuple[str, ...] = ()
    defer_phrases: tuple[str, ...] = ()
    negate_phrases: tuple[str, ...] = ()
    view_phrases: tuple[str, ...] = ()
    send_phrases: tuple[str, ...] = ()
    uncertain_markers: tuple[str, ...] = ()
    native_glossary: tuple[tuple[str, str], ...] = field(default_factory=tuple)


# Shared Unicode script patterns
_DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")
_BENGALI_RE = re.compile(r"[\u0980-\u09FF]")
_GURMUKHI_RE = re.compile(r"[\u0A00-\u0A7F]")
_GUJARATI_RE = re.compile(r"[\u0A80-\u0AFF]")
_ODIA_RE = re.compile(r"[\u0B00-\u0B7F]")
_TAMIL_RE = re.compile(r"[\u0B80-\u0BFF]")
_TELUGU_RE = re.compile(r"[\u0C00-\u0C7F]")
_KANNADA_RE = re.compile(r"[\u0C80-\u0CFF]")
_MALAYALAM_RE = re.compile(r"[\u0D00-\u0D7F]")
_MEITEI_RE = re.compile(r"[\uABC0-\uABFF]")
_OL_CHIKI_RE = re.compile(r"[\u1C50-\u1C7F]")
_ARABIC_RE = re.compile(r"[\u0600-\u06FF]")


SCHEDULED_INDIAN_LANGUAGES: tuple[LanguageSpec, ...] = (
    LanguageSpec(
        code="te",
        name="Telugu",
        script_family="telugu",
        script_pattern=_TELUGU_RE,
        native_markers=("లో", "ఉండాలి", "కావాలి", "వద్దు", "తర్వాత"),
        roman_markers=(
            "lo", "ki", "kuda", "ippudu", "undali", "avvali", "kavali", "cheddam",
            "tarvatha", "tarvata", "taruvatha", "vaddu", "oddu", "ledu", "avasaram",
            "unnadi", "cheyali", "pampali", "chudali", "chupinchali", "pettu", "pettali",
            "maaku", "naku", "memu", "manam", "ikkada", "eppudu", "kani",
            "akkarledu", "ayithe", "emo", "teliyadu", "decide",
        ),
        locative_markers=("lo", "ki"),
        require_phrases=("undali", "kavali", "avvali", "cheyali", "pettali", "ఉండాలి", "కావాలి", "చేయాలి"),
        defer_phrases=(
            "ippudu avasaram ledu", "ippudu vaddu", "ippudu oddu",
            "tarvatha decide cheddam", "decide cheddam",
            "tarvatha add cheddam", "tarvata add cheddam",
            "tarvatha", "tarvata", "taruvatha", "తర్వాత యాడ్ చేద్దాం", "తర్వాత",
        ),
        negate_phrases=("vaddu", "oddu", "akkarledu", "avasaram ledu", "వద్దు", "అక్కర్లేదు"),
        view_phrases=("display avvali", "show avvali", "kanipinchali", "chupinchali", "chudali", "చూపించాలి"),
        send_phrases=("pampali", "పంపాలి"),
        uncertain_markers=("emo", "teliyadu", "edo oka", "edo okati", "edo", "edaina", "vishayam"),
        native_glossary=(
            ("మొబైల్ యాప్", "mobile app"), ("ఆండ్రాయిడ్", "Android"), ("ఐఓఎస్", "iOS"),
            ("వెబ్‌సైట్", "website"), ("వెబ్ సైట్", "website"), ("వెబ్సైట్", "website"), ("యాప్", "app"),
            ("క్యాష్ ఆన్ డెలివరీ", "cash on delivery"), ("పేమెంట్ గేట్‌వే", "payment gateway"),
            ("డెబిట్ కార్డ్", "debit card"), ("క్రెడిట్ కార్డ్", "credit card"), ("యూపీఐ", "UPI"),
            ("ఫాస్ట్ డెలివరీ", "fast delivery"), ("ఎక్స్‌ప్రెస్ డెలివరీ", "express delivery"), ("డెలివరీ", "delivery"),
            ("ఫోన్ లాగిన్", "phone login"), ("కస్టమర్ లాగిన్", "customer login"), ("ఓటీపీ", "OTP"),
            ("పాత స్టాక్ ఇంపోర్ట్", "import old stock"), ("ఇన్వెంటరీ", "inventory"),
            ("కూపన్", "coupon"), ("డిస్కౌంట్", "discount"),
            ("లాగిన్", "login"), ("రిజిస్టర్", "register"), ("పేమెంట్", "payment"),
            ("మెనూ", "menu"), ("ఆర్డర్", "order"), ("బుకింగ్", "booking"),
            ("నోటిఫికేషన్", "notification"), ("ఇమెయిల్", "email"), ("పాస్‌వర్డ్", "password"), ("పాస్వర్డ్", "password"),
            ("కస్టమర్", "customer"), ("యూజర్", "user"), ("అడ్మిన్", "admin"),
            ("డ్యాష్‌బోర్డ్", "dashboard"), ("డ్యాష్బోర్డ్", "dashboard"),
            ("చాట్", "chat"), ("ప్రొఫైల్", "profile"), ("సెర్చ్", "search"),
            ("ఆప్షన్", "option"), ("లో", "in"),
        ),
    ),
    LanguageSpec(
        code="hi",
        name="Hindi",
        script_family="devanagari",
        script_pattern=_DEVANAGARI_RE,
        native_markers=("में", "चाहिए", "होना", "नहीं", "बाद में", "दिखाना", "दिखानी", "भेजना", "करना", "करनी", "है"),
        roman_markers=(
            "mein", "me", "chahiye", "chahie", "hona", "honi", "karna", "karni",
            "karenge", "baad", "abhi", "nahi", "nahin", "mat", "hai", "dikhao",
            "dikhana", "dikhani", "bhejo", "bhejna", "bhejni", "rakhna", "rakho",
            "banana", "banao", "humko", "mujhe", "hamein", "aur", "lekin", "phir",
            "pehle", "lagao", "lagana", "hoga", "milna", "milni", "zaroori", "shayad",
        ),
        locative_markers=("mein", "me", "में"),
        require_phrases=(
            "hona chahiye", "honi chahiye", "milna chahiye", "chahiye", "chahie",
            "banana hai", "rakhna hai", "lagana hai", "karna hai",
            "होना चाहिए", "होनी चाहिए", "मिलना चाहिए", "चाहिए", "बनाना है", "रखना है", "लगाना है", "करना है", "जोड़ना है",
        ),
        defer_phrases=("baad mein add karenge", "baad me add karenge", "baad mein", "baad me", "phir kabhi", "abhi nahi", "abhi nahin", "बाद में जोड़ेंगे", "बाद में"),
        negate_phrases=("nahi chahiye", "nahin chahiye", "nahi hai", "nahin hai", "zaroori nahi hai", "zaroori nahi", "mat rakho", "mat lagao", "नहीं चाहिए", "नहीं है"),
        view_phrases=(
            "dikhani chahiye", "dikhana hai", "dikhan na hai", "dikhao",
            "दिखाना है", "दिखानी है", "दिखाना चाहिए", "दिखानी चाहिए", "दिखना चाहिए", "दिखान ना है", "दिखाओ", "देखना है",
        ),
        send_phrases=("bhejni chahiye", "bhejna hai", "bhejo", "भेजना है", "भेजनी है", "भेजना चाहिए", "भेजो"),
        uncertain_markers=("shayad", "pata nahi", "lagta nahi", "kuchh naya", "kuch naya", "koi bhi", "kuch bhi", "शायद", "पता नहीं"),
        native_glossary=(
            ("मोबाइल ऐप", "mobile app"), ("एंड्रॉइड", "Android"), ("आईओएस", "iOS"),
            ("कैश ऑन डिलीवरी", "cash on delivery"), ("पेमेंट गेटवे", "payment gateway"),
            ("डेबिट कार्ड", "debit card"), ("क्रेडिट कार्ड", "credit card"), ("यूपीआई", "UPI"),
            ("फास्ट डिलीवरी", "fast delivery"), ("एक्सप्रेस डिलीवरी", "express delivery"), ("डिलीवरी", "delivery"),
            ("फोन लॉगिन", "phone login"), ("कस्टमर लॉगिन", "customer login"), ("ओटीपी", "OTP"),
            ("इन्वेंटरी", "inventory"), ("कूपन", "coupon"), ("डिस्काउंट", "discount"),
            ("वेबसाइट", "website"), ("ऐप", "app"), ("लॉगिन", "login"),
            ("रजिस्टर", "register"), ("पेमेंट", "payment"), ("मेनू", "menu"),
            ("ऑर्डर", "order"), ("बुकिंग", "booking"), ("नोटिफिकेशन", "notification"),
            ("ईमेल", "email"), ("पासवर्ड", "password"), ("यूजर", "user"),
            ("एडमिन", "admin"), ("डैशबोर्ड", "dashboard"), ("चैट", "chat"),
            ("प्रोफाइल", "profile"), ("सर्च", "search"), ("कार्ट", "cart"),
            ("चेकआउट", "checkout"), ("कीमतें", "prices"), ("कीमत", "price"),
            ("लोकेशन", "location"), ("रिपोर्ट", "report"), ("एनालिटिक्स", "analytics"),
            ("फीचर", "feature"), ("ऑप्शन", "option"), ("खाता", "account"),
            ("ग्राहक", "customer"), ("मोबाइल", "mobile"), ("में", "in"),
        ),
    ),
    LanguageSpec(
        code="ta",
        name="Tamil",
        script_family="tamil",
        script_pattern=_TAMIL_RE,
        native_markers=("இல்", "வேண்டும்", "வேண்டாம்", "பிறகு"),
        roman_markers=("la", "venum", "vendum", "vendam", "venam", "apram", "appuram", "pannanum", "kaattu", "anuppu", "illa", "irukkanum"),
        locative_markers=("la", "il"),
        require_phrases=("irukkanum", "venum", "vendum", "pannanum", "வேண்டும்"),
        defer_phrases=("apram add pannalam", "appuram add pannalam", "apram", "appuram", "piragu", "பிறகு"),
        negate_phrases=("vendam", "venam", "thevai illa", "வேண்டாம்"),
        view_phrases=("kaattu", "kaatanum", "காட்டு"),
        send_phrases=("anuppu", "anuppanum", "அனுப்பு"),
        native_glossary=(
            ("வெப்சைட்", "website"), ("லாகின்", "login"), ("பேமெண்ட்", "payment"),
            ("மெனு", "menu"), ("ஆர்டர்", "order"), ("புக்கிங்", "booking"),
            ("நோட்டிபிகேஷன்", "notification"), ("யூசர்", "user"), ("அட்மின்", "admin"),
        ),
    ),
    LanguageSpec(
        code="kn",
        name="Kannada",
        script_family="kannada",
        script_pattern=_KANNADA_RE,
        native_markers=("ಅಲ್ಲಿ", "ಬೇಕು", "ಬೇಡ", "ನಂತರ"),
        roman_markers=("alli", "beku", "beda", "aamele", "madbeku", "torisu", "kaluhisu", "irabeku"),
        locative_markers=("alli", "nalli"),
        require_phrases=("irabeku", "beku", "madbeku", "ಬೇಕು"),
        defer_phrases=("aamele add madona", "aamele", "nanthara", "ನಂತರ"),
        negate_phrases=("beda", "bekagilla", "ಬೇಡ"),
        view_phrases=("torisu", "ತೋರಿಸು"),
        send_phrases=("kaluhisu", "ಕಳುಹಿಸು"),
        native_glossary=(
            ("ವೆಬ್‌ಸೈಟ್", "website"), ("ಲಾಗಿನ್", "login"), ("ಪೇಮೆಂಟ್", "payment"),
            ("ಮೆನು", "menu"), ("ಆರ್ಡರ್", "order"), ("ಬುಕಿಂಗ್", "booking"),
        ),
    ),
    LanguageSpec(
        code="ml",
        name="Malayalam",
        script_family="malayalam",
        script_pattern=_MALAYALAM_RE,
        native_markers=("ഇൽ", "വേണം", "വേണ്ട", "പിന്നെ"),
        roman_markers=("il", "venam", "venda", "pinne", "cheyyanam", "kanikkanam", "ayakkanam", "undavanam"),
        locative_markers=("il",),
        require_phrases=("undavanam", "venam", "cheyyanam", "വേണം"),
        defer_phrases=("pinne add cheyyam", "pinne", "പിന്നെ"),
        negate_phrases=("venda", "vendatha", "വേണ്ട"),
        view_phrases=("kanikkanam", "kanikkuka"),
        send_phrases=("ayakkanam", "ayakkuka"),
        native_glossary=(
            ("വെബ്സൈറ്റ്", "website"), ("ലോഗിൻ", "login"), ("പേയ്‌മെന്റ്", "payment"),
            ("മെനു", "menu"), ("ഓർഡർ", "order"), ("ബുക്കിംഗ്", "booking"),
        ),
    ),
    LanguageSpec(
        code="bn",
        name="Bengali",
        script_family="bengali",
        script_pattern=_BENGALI_RE,
        native_markers=("তে", "লাগবে", "দরকার", "পরে"),
        roman_markers=("te", "lagbe", "dorkar", "pore", "korbo", "dekhao", "pathao", "lagbe na", "chai"),
        locative_markers=("te", "e"),
        require_phrases=("lagbe", "dorkar", "chai", "thakte hobe", "লাগবে", "দরকার"),
        defer_phrases=("pore add korbo", "pore", "পরে"),
        negate_phrases=("lagbe na", "dorkar nei", "chai na", "লাগবে না", "দরকার নেই"),
        view_phrases=("dekhao", "dekhate hobe"),
        send_phrases=("pathao", "pathate hobe"),
        native_glossary=(
            ("ওয়েবসাইট", "website"), ("লগইন", "login"), ("পেমেন্ট", "payment"),
            ("মেনু", "menu"), ("অর্ডার", "order"), ("বুকিং", "booking"),
        ),
    ),
    LanguageSpec(
        code="mr",
        name="Marathi",
        script_family="devanagari",
        script_pattern=_DEVANAGARI_RE,
        native_markers=("मध्ये", "पाहिजे", "आहे", "नको", "नंतर"),
        roman_markers=("madhye", "pahije", "nako", "nantar", "karayche", "dakhva", "pathva", "hava"),
        locative_markers=("madhye",),
        require_phrases=("pahije", "hava", "asayla pahije", "पाहिजे"),
        defer_phrases=("nantar add karu", "nantar", "नंतर"),
        negate_phrases=("nako", "nahi pahije", "नको"),
        view_phrases=("dakhva", "दाखवा"),
        send_phrases=("pathva", "पाठवा"),
        native_glossary=(("वेबसाइट", "website"), ("लॉगिन", "login"), ("पेमेंट", "payment"), ("मध्ये", "in")),
    ),
    LanguageSpec(
        code="gu",
        name="Gujarati",
        script_family="gujarati",
        script_pattern=_GUJARATI_RE,
        native_markers=("માં", "જોઈએ", "નથી", "પછી"),
        roman_markers=("ma", "joiye", "joi", "nathi", "pachhi", "rakhvu", "batavo", "moklo"),
        locative_markers=("ma",),
        require_phrases=("joiye", "hova joiye", "rakhvu chhe", "જોઈએ"),
        defer_phrases=("pachhi add karishu", "pachhi", "પછી"),
        negate_phrases=("nathi joitu", "nathi", "નથી જોઈતું"),
        view_phrases=("batavo",),
        send_phrases=("moklo",),
        native_glossary=(("વેબસાઇટ", "website"), ("લોગિન", "login"), ("પેમેન્ટ", "payment")),
    ),
    LanguageSpec(
        code="pa",
        name="Punjabi",
        script_family="gurmukhi",
        script_pattern=_GURMUKHI_RE,
        native_markers=("ਵਿੱਚ", "ਚਾਹੀਦਾ", "ਨਹੀਂ", "ਬਾਅਦ"),
        roman_markers=("vich", "chahida", "chahidi", "nahin", "baad vich", "karna", "dikhao", "bhejo"),
        locative_markers=("vich",),
        require_phrases=("chahida", "chahidi", "hona chahida", "ਚਾਹੀਦਾ"),
        defer_phrases=("baad vich", "baad ch", "ਬਾਅਦ ਵਿੱਚ"),
        negate_phrases=("nahi chahida", "nahin chahida", "ਨਹੀਂ ਚਾਹੀਦਾ"),
        view_phrases=("dikhao",),
        send_phrases=("bhejo",),
        native_glossary=(("ਵੈੱਬਸਾਈਟ", "website"), ("ਲੌਗਇਨ", "login"), ("ਪੇਮੈਂਟ", "payment")),
    ),
    LanguageSpec(
        code="or",
        name="Odia",
        script_family="odia",
        script_pattern=_ODIA_RE,
        native_markers=("ରେ", "ଦରକାର", "ନାହିଁ", "ପରେ"),
        roman_markers=("re", "darkar", "nahi", "pare", "kariba", "dekhao"),
        locative_markers=("re",),
        require_phrases=("darkar", "thiba darkar", "ଦରକାର"),
        defer_phrases=("pare", "ପରେ"),
        negate_phrases=("darkar nahi", "ନାହିଁ"),
        native_glossary=(("ୱେବସାଇଟ୍", "website"), ("ଲଗଇନ୍", "login"), ("ପେମେଣ୍ଟ", "payment")),
    ),
    LanguageSpec(
        code="as",
        name="Assamese",
        script_family="bengali",
        script_pattern=_BENGALI_RE,
        native_markers=("ৰ", "ৱ", "লাগে", "নালাগে", "পিছত"),
        roman_markers=("ot", "lage", "nalage", "pisot"),
        locative_markers=("ot",),
        require_phrases=("lage", "লাগে"),
        defer_phrases=("pisot", "পিছত"),
        negate_phrases=("nalage", "নালাগে"),
        native_glossary=(("ৱেবছাইট", "website"), ("লগইন", "login")),
    ),
    LanguageSpec(
        code="ne",
        name="Nepali",
        script_family="devanagari",
        script_pattern=_DEVANAGARI_RE,
        native_markers=("छ", "पर्छ", "चाहिँदैन", "पछि"),
        roman_markers=("ma", "chahincha", "parcha", "chahidaina", "pachhi"),
        locative_markers=("ma",),
        require_phrases=("chahincha", "parcha", "चाहिन्छ", "पर्छ"),
        defer_phrases=("pachhi", "पछि"),
        negate_phrases=("chahidaina", "चाहिँदैन"),
        native_glossary=(("वेबसाइट", "website"), ("लगइन", "login")),
    ),
    LanguageSpec(
        code="ur",
        name="Urdu",
        script_family="arabic",
        script_pattern=_ARABIC_RE,
        native_markers=("میں", "چاہیے", "نہیں", "بعد میں"),
        roman_markers=(),
        locative_markers=("mein",),
        require_phrases=("chahiye", "hona chahiye", "چاہیے"),
        defer_phrases=("baad mein", "بعد میں"),
        negate_phrases=("nahi chahiye", "نہیں چاہیے"),
        native_glossary=(("ویب سائٹ", "website"), ("لاگ ان", "login"), ("ادائیگی", "payment")),
    ),
    LanguageSpec(
        code="kok",
        name="Konkani",
        script_family="devanagari",
        script_pattern=_DEVANAGARI_RE,
        native_markers=("जाय", "नाका", "उपरांत"),
        roman_markers=("jai", "naka", "uprant"),
        require_phrases=("jai", "जाय"),
        defer_phrases=("uprant", "उपरांत"),
        negate_phrases=("naka", "नाका"),
    ),
    LanguageSpec(
        code="mai",
        name="Maithili",
        script_family="devanagari",
        script_pattern=_DEVANAGARI_RE,
        native_markers=("मे", "चाही", "नै", "बाद मे"),
        roman_markers=("chahi", "nai chahi"),
        require_phrases=("chahi", "चाही"),
        defer_phrases=("बाद मे",),
        negate_phrases=("nai chahi", "नै चाही"),
    ),
    LanguageSpec(
        code="doi",
        name="Dogri",
        script_family="devanagari",
        script_pattern=_DEVANAGARI_RE,
        native_markers=("च", "लोड़", "नेईं"),
        require_phrases=("लोड़", "चाहिदा"),
        negate_phrases=("नेईं",),
    ),
    LanguageSpec(
        code="brx",
        name="Bodo",
        script_family="devanagari",
        script_pattern=_DEVANAGARI_RE,
        native_markers=("आव", "नांगौ", "नाङा"),
        require_phrases=("नांगौ",),
        negate_phrases=("नाङा",),
    ),
    LanguageSpec(
        code="sa",
        name="Sanskrit",
        script_family="devanagari",
        script_pattern=_DEVANAGARI_RE,
        native_markers=("अस्ति", "भवतु", "मास्तु"),
        require_phrases=("भवतु", "आवश्यकम्"),
        negate_phrases=("मास्तु", "न आवश्यकम्"),
    ),
    LanguageSpec(
        code="mni",
        name="Manipuri",
        script_family="meitei",
        script_pattern=_MEITEI_RE,
        native_markers=("ꯗ", "ꯃꯊꯧ", "ꯇꯧꯔꯣꯏ"),
        require_phrases=("ꯃꯊꯧ",),
        negate_phrases=("ꯇꯧꯔꯣꯏ",),
    ),
    LanguageSpec(
        code="sat",
        name="Santali",
        script_family="ol_chiki",
        script_pattern=_OL_CHIKI_RE,
        native_markers=("ᱨᱮ", "ᱞᱟᱹᱠᱛᱤ", "ᱵᱟᱝ"),
        require_phrases=("ᱞᱟᱹᱠᱛᱤ",),
        negate_phrases=("ᱵᱟᱝ",),
    ),
    LanguageSpec(
        code="ks",
        name="Kashmiri",
        script_family="arabic",
        script_pattern=_ARABIC_RE,
        native_markers=("منٛز", "پَزِ", "نہٕ"),
        require_phrases=("پَزِ",),
        negate_phrases=("نہٕ",),
    ),
    LanguageSpec(
        code="sd",
        name="Sindhi",
        script_family="arabic",
        script_pattern=_ARABIC_RE,
        native_markers=("۾", "گهرجي", "نه"),
        require_phrases=("گهرجي",),
        negate_phrases=("نه گهرجي",),
    ),
)

LANGUAGE_BY_CODE: dict[str, LanguageSpec] = {
    spec.code: spec for spec in SCHEDULED_INDIAN_LANGUAGES
}
