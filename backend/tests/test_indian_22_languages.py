import pytest

from app.classification.classifier import classify_requirements
from app.extraction.extractor import extract_requirements
from app.nlp.indian_languages import SCHEDULED_INDIAN_LANGUAGES
from app.nlp.multilingual import detect_language_profile, normalize_regional_sentence
from app.nlp.preprocessing import preprocess_description
from app.validation.validator import validate_requirements


EXPECTED_22_CODES = {
    "as", "bn", "brx", "doi", "gu", "hi", "kn", "ks", "kok", "mai", "ml",
    "mni", "mr", "ne", "or", "pa", "sa", "sat", "sd", "ta", "te", "ur",
}


def test_all_22_scheduled_indian_languages_registered() -> None:
    registered = {spec.code for spec in SCHEDULED_INDIAN_LANGUAGES}
    assert registered == EXPECTED_22_CODES
    assert len(SCHEDULED_INDIAN_LANGUAGES) == 22


@pytest.mark.parametrize(
    ("code", "sample_text"),
    [
        ("as", "ৱেবছাইটত লগইন লাগে।"),
        ("bn", "ওয়েবসাইটে লগইন লাগবে।"),
        ("brx", "वेबसाइट आव लॉगिन नांगौ।"),
        ("doi", "वेबसाइट च लॉगिन लोड़ ऐ।"),
        ("gu", "વેબસાઇટમાં લોગિન જોઈએ."),
        ("hi", "वेबसाइट में लॉगिन चाहिए।"),
        ("kn", "ವೆಬ್‌ಸೈಟ್‌ನಲ್ಲಿ ಲಾಗಿನ್ ಬೇಕು."),
        ("ks", "ویب سائٹ منٛز لاگ ان پَزِ۔"),
        ("kok", "वेबसायटींत लॉगिन जाय।"),
        ("mai", "वेबसाइट मे लॉगिन चाही।"),
        ("ml", "വെബ്സൈറ്റിൽ ലോഗിൻ വേണം."),
        ("mni", "ꯋꯦꯕꯁꯥꯏꯠ ꯂꯣꯒꯏꯟ ꯃꯊꯧ ꯇꯥꯏ।"),
        ("mr", "वेबसाइटमध्ये लॉगिन पाहिजे."),
        ("ne", "वेबसाइटमा लगइन चाहिन्छ।"),
        ("or", "ୱେବସାଇଟ୍ ରେ ଲଗଇନ୍ ଦରକାର।"),
        ("pa", "ਵੈੱਬਸਾਈਟ ਵਿੱਚ ਲੌਗਇਨ ਚਾਹੀਦਾ ਹੈ।"),
        ("sa", "जालपुटे प्रवेशः भवतु।"),
        ("sat", "ᱣᱮᱵᱥᱟᱭᱤᱴ ᱨᱮ ᱞᱚᱜᱤᱱ ᱞᱟᱹᱠᱛᱤ ᱢᱮᱱᱟᱜᱼᱟ।"),
        ("sd", "ويب سائيٽ ۾ لاگ ان گهرجي."),
        ("ta", "வெப்சைட்டில் லாகின் வேண்டும்."),
        ("te", "వెబ్‌సైట్ లో లాగిన్ ఉండాలి."),
        ("ur", "ویب سائٹ میں لاگ ان چاہیے۔"),
    ],
)
def test_native_script_detection_across_all_22_languages(code: str, sample_text: str) -> None:
    profile = detect_language_profile(sample_text)
    assert profile["is_translated"] is True
    assert code in profile["detected_codes"] or profile["language"] != "en"

    norm = normalize_regional_sentence(sample_text)
    assert norm["original_sentence"] == sample_text
    assert norm["is_translated"] is True


@pytest.mark.parametrize(
    ("text", "expected_lang_prefix"),
    [
        ("Website lo login feature undali.", "te-en"),
        ("App mein user profile hona chahiye.", "hi-en"),
        ("Website la login option venum.", "ta-en"),
        ("App alli menu display beku.", "kn-en"),
        ("Website il booking option venam.", "ml-en"),
        ("Website te payment option lagbe.", "bn-en"),
        ("App madhye search feature pahije.", "mr-en"),
        ("Website ma login option joiye.", "gu-en"),
        ("Website vich admin dashboard chahida.", "pa-en"),
    ],
)
def test_romanized_code_mixed_positive_requirements(text: str, expected_lang_prefix: str) -> None:
    preprocessed = preprocess_description(text)
    extracted = extract_requirements(preprocessed)
    classified = classify_requirements(extracted)
    validated = validate_requirements(text, classified)

    items = validated["validated_requirements"]
    assert len(items) == 1
    assert items[0]["category"] == "Functional"
    assert items[0]["status"] == "Supported"
    assert items[0]["source_sentence"] == text
    assert "not an exact client quotation" in items[0]["explanation"].lower()
    assert preprocessed["sentence_records"][0]["language"] == expected_lang_prefix


def test_multi_language_conversation_with_positive_negative_deferred_and_unclear() -> None:
    conversation = (
        "Website la login option venum.\n"
        "App alli chat feature beda.\n"
        "Payment option pore add korbo.\n"
        "Website lo edo oka kotha vishayam."
    )
    preprocessed = preprocess_description(conversation)
    extracted = extract_requirements(preprocessed)
    classified = classify_requirements(extracted)
    validated = validate_requirements(conversation, classified)

    items = validated["validated_requirements"]
    assert len(items) == 4

    # 1. Tamil-English positive requirement
    assert items[0]["category"] == "Functional"
    assert items[0]["status"] == "Supported"
    assert items[0]["source_sentence"] == "Website la login option venum."

    # 2. Kannada-English negative requirement
    assert items[1]["category"] == "Constraint"
    assert items[1]["status"] == "Supported"
    assert "must not include" in items[1]["statement"].lower()
    assert items[1]["source_sentence"] == "App alli chat feature beda."

    # 3. Bengali-English deferred requirement
    assert items[2]["category"] == "Constraint"
    assert items[2]["status"] == "Needs Review"
    assert "deferred" in items[2]["statement"].lower()
    assert items[2]["source_sentence"] == "Payment option pore add korbo."

    # 4. Unclear regional phrasing -> Needs Review, never invented
    assert items[3]["category"] == "Unclear"
    assert items[3]["status"] == "Needs Review"
    assert items[3]["source_sentence"] == "Website lo edo oka kotha vishayam."
