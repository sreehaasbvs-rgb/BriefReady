from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app.classification.classifier import classify_requirements
from app.database.session import create_db_engine, get_db, init_db
from app.extraction.extractor import extract_requirements
from app.main import app
from app.nlp.multilingual import detect_language_profile, normalize_regional_sentence
from app.nlp.preprocessing import preprocess_description
from app.validation.validator import validate_requirements


@pytest.fixture()
def client(tmp_path: Path):
    """Provide an authenticated FastAPI TestClient backed by an isolated SQLite DB."""
    db_file = tmp_path / "test_multilingual.db"
    test_engine = create_db_engine(f"sqlite:///{db_file}")
    init_db(target_engine=test_engine)
    session_factory = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

    def _override_get_db():
        db = session_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as test_client:
        signup = test_client.post(
            "/api/v1/auth/signup",
            json={
                "full_name": "Multilingual Tester",
                "email": "multi@example.com",
                "password": "password123",
            },
        )
        test_client.headers.update(
            {"Authorization": f"Bearer {signup.json()['access_token']}"}
        )
        yield test_client

    app.dependency_overrides.clear()
    test_engine.dispose()


def test_language_detection_for_english_telugu_hindi_and_mixed() -> None:
    assert detect_language_profile("Users must log in with email.")["language"] == "en"
    assert detect_language_profile("Website lo login feature undali.")["language"] == "te-en"
    assert detect_language_profile("App mein booking option chahiye.")["language"] == "hi-en"
    assert detect_language_profile("వెబ్‌సైట్ లో లాగిన్ ఉండాలి.")["has_telugu"] is True
    assert detect_language_profile("वेबसाइट में लॉगिन होना चाहिए।")["has_hindi"] is True


def test_tenglish_mixed_brief_extracts_login_email_and_defers_payment() -> None:
    brief = (
        "Website lo login feature undali. "
        "Users should login using email. "
        "Payment option tarvatha add cheddam."
    )
    preprocessed = preprocess_description(brief)
    extracted = extract_requirements(preprocessed)
    classified = classify_requirements(extracted)
    validated = validate_requirements(brief, classified)

    items = validated["validated_requirements"]
    assert len(items) == 3

    # 1. Login functionality required & original Telugu-English quote preserved
    login_item = items[0]
    assert "login" in login_item["statement"].lower()
    assert login_item["category"] == "Functional"
    assert login_item["status"] == "Supported"
    assert login_item["source_sentence"] == "Website lo login feature undali."
    assert "not an exact client quotation" in login_item["explanation"].lower()

    # 2. Email-based login required
    email_item = items[1]
    assert "email" in email_item["statement"].lower()
    assert email_item["category"] == "Functional"
    assert email_item["status"] == "Supported"
    assert email_item["source_sentence"] == "Users should login using email."

    # 3. Payment functionality deferred -> NOT Functional / NOT Supported
    payment_item = items[2]
    assert "deferred" in payment_item["statement"].lower()
    assert payment_item["category"] == "Constraint"
    assert payment_item["status"] == "Needs Review"
    assert payment_item["source_sentence"] == "Payment option tarvatha add cheddam."


def test_hinglish_multi_message_chat_with_negation_and_deferral() -> None:
    chat = (
        "[10:15] Client: App mein user profile hona chahiye.\n"
        "[10:16] Client: Chat feature nahi chahiye.\n"
        "[10:17] Client: Analytics dashboard baad mein add karenge."
    )
    preprocessed = preprocess_description(chat)
    extracted = extract_requirements(preprocessed)
    classified = classify_requirements(extracted)
    validated = validate_requirements(chat, classified)

    items = validated["validated_requirements"]
    assert len(items) == 3

    assert items[0]["category"] == "Functional"
    assert items[0]["status"] == "Supported"
    assert items[0]["source_sentence"] == "App mein user profile hona chahiye."

    assert "must not include" in items[1]["statement"].lower()
    assert items[1]["status"] == "Supported"
    assert items[1]["source_sentence"] == "Chat feature nahi chahiye."

    assert items[2]["category"] == "Constraint"
    assert items[2]["status"] == "Needs Review"
    assert items[2]["source_sentence"] == "Analytics dashboard baad mein add karenge."


def test_native_telugu_and_hindi_scripts_and_uncertain_phrases() -> None:
    te_norm = normalize_regional_sentence("వెబ్‌సైట్ లో లాగిన్ ఉండాలి.")
    assert te_norm["is_translated"] is True
    assert "login" in te_norm["normalized_sentence"].lower()
    assert te_norm["original_sentence"] == "వెబ్‌సైట్ లో లాగిన్ ఉండాలి."

    hi_norm = normalize_regional_sentence("मेनू दिखाना है")
    assert hi_norm["is_translated"] is True
    assert "menu" in hi_norm["normalized_sentence"].lower()

    unclear_norm = normalize_regional_sentence("Website lo edo oka kotha vishayam pettali.")
    assert unclear_norm["is_translated"] is True
    assert unclear_norm["is_uncertain"] is True


def test_end_to_end_api_for_mixed_chat_excludes_deferred_from_confirmed_scope(
    client: TestClient,
) -> None:
    brief = (
        "Website lo login feature undali. "
        "Users should login using email. "
        "Payment option tarvatha add cheddam."
    )
    analyze_resp = client.post(
        "/api/v1/projects/analyze",
        json={"project_name": "Mixed Chat Cafe", "description": brief},
    )
    assert analyze_resp.status_code == 200
    data = analyze_resp.json()
    project_id = data["project_id"]

    report_resp = client.post(
        f"/api/v1/projects/{project_id}/report",
        json={"project_name": "Mixed Chat Cafe"},
    )
    assert report_resp.status_code == 201
    report = report_resp.json()["report"]

    func_text = " ".join(r["statement"].lower() for r in report["functional_requirements"])
    assert "login" in func_text
    assert "email" in func_text
    assert "payment" not in func_text


def test_hinglish_regression_expressions() -> None:
    chat = (
        "Website mein search option chahiye. "
        "Order history dikhani chahiye. "
        "Email notification bhejni chahiye. "
        "Dark mode baad mein add karenge."
    )
    preprocessed = preprocess_description(chat)
    extracted = extract_requirements(preprocessed)
    classified = classify_requirements(extracted)
    validated = validate_requirements(chat, classified)

    items = validated["validated_requirements"]
    assert len(items) == 4

    assert items[0]["category"] == "Functional"
    assert items[0]["status"] == "Supported"
    assert items[0]["source_sentence"] == "Website mein search option chahiye."

    assert items[1]["category"] == "Functional"
    assert items[1]["status"] == "Supported"
    assert items[1]["source_sentence"] == "Order history dikhani chahiye."

    assert items[2]["category"] == "Functional"
    assert items[2]["status"] == "Supported"
    assert items[2]["source_sentence"] == "Email notification bhejni chahiye."

    assert items[3]["category"] == "Constraint"
    assert items[3]["status"] == "Needs Review"
    assert items[3]["source_sentence"] == "Dark mode baad mein add karenge."


def test_explicit_and_uncertain_hinglish_negations() -> None:
    chat = (
        "Chat feature nahi chahiye. "
        "Payment option nahi chahiye. "
        "Login mandatory nahi hai. "
        "Shayad notification feature nahi chahiye."
    )
    preprocessed = preprocess_description(chat)
    extracted = extract_requirements(preprocessed)
    classified = classify_requirements(extracted)
    validated = validate_requirements(chat, classified)

    items = validated["validated_requirements"]
    assert len(items) == 4

    # Explicit negations -> Supported Constraints with original quotes preserved
    for idx, expected_src in enumerate([
        "Chat feature nahi chahiye.",
        "Payment option nahi chahiye.",
        "Login mandatory nahi hai.",
    ]):
        assert items[idx]["category"] == "Constraint"
        assert items[idx]["status"] == "Supported"
        assert items[idx]["source_sentence"] == expected_src
        assert "must not" in items[idx]["statement"].lower()
        assert "not an exact client quotation" in items[idx]["explanation"].lower()

    # Uncertain negation ("Shayad ...") -> Needs Review, never Supported
    assert items[3]["status"] == "Needs Review"
    assert items[3]["source_sentence"] == "Shayad notification feature nahi chahiye."
