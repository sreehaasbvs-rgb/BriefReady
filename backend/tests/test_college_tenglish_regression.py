from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app.classification.classifier import classify_requirements
from app.database.session import create_db_engine, get_db, init_db
from app.extraction.extractor import extract_requirements
from app.extraction.missing_info import detect_missing_information
from app.generation.question_generator import generate_clarification_questions
from app.main import app
from app.nlp.preprocessing import preprocess_description
from app.validation.validator import validate_requirements

COLLEGE_BRIEF = (
    "I need a website for my college. "
    "Students ki login facility undali and each student should have a separate dashboard. "
    "Dashboard lo attendance, marks and timetable display avvali. "
    "Website mobile lo kuda properly work avvali. "
    "Admin should be able to manage student details. "
    "Payment gateway ippudu avasaram ledu, we can add it in the next phase. "
    "Notifications feature kuda kavali, but notification types tarvatha decide cheddam."
)


@pytest.fixture()
def client(tmp_path: Path):
    """Provide a FastAPI TestClient backed by an isolated temporary SQLite database."""
    db_file = tmp_path / "test_college_tenglish.db"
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
        yield test_client

    app.dependency_overrides.clear()
    test_engine.dispose()


def _auth_headers(client: TestClient) -> dict[str, str]:
    resp = client.post(
        "/api/v1/auth/signup",
        json={
            "full_name": "College Planner",
            "email": "college_tenglish@example.com",
            "password": "password123",
        },
    )
    assert resp.status_code == 201
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


def test_college_tenglish_extraction_classification_and_evidence_preservation() -> None:
    preprocessed = preprocess_description(COLLEGE_BRIEF)
    extracted = extract_requirements(preprocessed)
    classified = classify_requirements(extracted)
    validated = validate_requirements(COLLEGE_BRIEF, classified)

    items = validated["validated_requirements"]
    by_stmt = {item["statement"].lower(): item for item in items}

    # 1. College website high-level intention -> Business & Supported (NOT Unclear)
    college_items = [i for i in items if "college" in i["statement"].lower()]
    assert len(college_items) == 1
    assert college_items[0]["category"] == "Business"
    assert college_items[0]["status"] == "Supported"

    # 2. Student login + separate dashboard
    assert any("login" in s and items_i["category"] == "Functional" and items_i["status"] == "Supported" for s, items_i in by_stmt.items())
    assert any("separate dashboard" in s and items_i["category"] == "Functional" and items_i["status"] == "Supported" for s, items_i in by_stmt.items())

    # 3. Dashboard attendance, marks, timetable display
    for topic in ("attendance", "marks", "timetable"):
        matching = [i for i in items if topic in i["statement"].lower()]
        assert matching, f"Expected extracted requirement for {topic}"
        assert matching[0]["category"] == "Functional"
        assert matching[0]["status"] == "Supported"
        assert matching[0]["source_sentence"] == "Dashboard lo attendance, marks and timetable display avvali."

    # 4. Mobile responsiveness -> Non-functional & Supported
    mobile_items = [i for i in items if "mobile" in i["statement"].lower()]
    assert len(mobile_items) == 1
    assert mobile_items[0]["category"] == "Non-functional"
    assert mobile_items[0]["status"] == "Supported"
    assert mobile_items[0]["source_sentence"] == "Website mobile lo kuda properly work avvali."

    # 5. Admin student management -> Functional & Supported
    admin_items = [i for i in items if "manage student details" in i["statement"].lower()]
    assert len(admin_items) == 1
    assert admin_items[0]["category"] == "Functional"
    assert admin_items[0]["status"] == "Supported"

    # 6. Payment gateway deferred -> Constraint & Needs Review, NOT Functional
    pay_items = [i for i in items if "payment gateway" in i["statement"].lower()]
    assert len(pay_items) == 1
    assert pay_items[0]["category"] == "Constraint"
    assert pay_items[0]["status"] == "Needs Review"
    assert "deferred" in pay_items[0]["statement"].lower()
    assert pay_items[0]["source_sentence"] == "Payment gateway ippudu avasaram ledu, we can add it in the next phase."

    # 7. Notifications requested, notification types undecided
    notif_req = [i for i in items if "notifications feature" in i["statement"].lower()]
    assert notif_req and notif_req[0]["category"] == "Functional" and notif_req[0]["status"] == "Supported"

    notif_types = [i for i in items if "notification types" in i["statement"].lower()]
    assert notif_types and notif_types[0]["category"] == "Constraint" and notif_types[0]["status"] == "Needs Review"


def test_college_tenglish_generates_domain_specific_questions_and_excludes_deferred_scope(
    client: TestClient,
) -> None:
    headers = _auth_headers(client)
    analyze_resp = client.post(
        "/api/v1/projects/analyze",
        json={"project_name": "College Portal", "description": COLLEGE_BRIEF},
        headers=headers,
    )
    assert analyze_resp.status_code == 200
    data = analyze_resp.json()
    project_id = data["project_id"]

    questions = data["clarification_questions"]
    q_texts = " ".join(q["question_text"].lower() for q in questions)

    # Project-specific questions generated
    assert "faculty" in q_texts
    assert "attendance" in q_texts
    assert "marksheet" in q_texts or "marks" in q_texts
    assert "notification" in q_texts
    assert "student records" in q_texts
    assert "student information should be visible to faculty" in q_texts

    # Payment gateway was deferred by client -> should not ask customer payment method OR generic workflow question
    assert "how would you like customers to pay" not in q_texts
    assert "specific outcome or user workflow" not in q_texts
    assert len(questions) == 6
    # Irrelevant e-commerce/upload/CMS/hosting/audience questions must not be generated for college brief
    assert "receive updates about their orders" not in q_texts
    assert "save or upload" not in q_texts
    assert "content, items, or prices" not in q_texts
    assert "domain or hosting" not in q_texts
    assert "at the same time" not in q_texts
    assert "sensitive personal, health, or financial" not in q_texts

    # Only ONE notification question (for notification types) with undecided reason
    notif_qs = [q for q in questions if "notification" in q["question_text"].lower()]
    assert len(notif_qs) == 1
    assert "undecided" in notif_qs[0]["reason"].lower()
    assert "deferred for later" not in notif_qs[0]["reason"].lower()

    # Verify prioritization: Dashboard/Attendance/Student-info are High; Marksheets/Notifications/Student-records are Medium
    by_q = {q["question_text"].lower(): q for q in questions}
    for text, prio in by_q.items():
        if "separate dashboards" in text or "update attendance" in text or "student information should be visible" in text:
            assert prio["priority"] == "High"
        if "download their marksheets" in text or "types of notifications" in text or "student records" in text:
            assert prio["priority"] == "Medium"

    # Missing info distinguishes missing_requirement vs technical_planning
    missing_raw = detect_missing_information(COLLEGE_BRIEF)
    decision_types = {m["category"]: m.get("decision_type") for m in missing_raw["missing_information"]}
    assert decision_types.get("Dashboard access") == "missing_requirement"
    assert decision_types.get("Deployment") == "technical_planning"

    # Execution report must exclude deferred payment gateway from confirmed functional/integration scope
    rep_resp = client.post(
        f"/api/v1/projects/{project_id}/report",
        json={"project_name": "College Portal"},
        headers=headers,
    )
    assert rep_resp.status_code == 201
    report = rep_resp.json()["report"]
    confirmed_func = " ".join(r["statement"].lower() for r in report["functional_requirements"])
    assert "payment gateway" not in confirmed_func
    assert "attendance" in confirmed_func
    assert "marks" in confirmed_func
    assert "timetable" in confirmed_func


def test_ecommerce_and_healthcare_domains_still_receive_appropriate_questions() -> None:
    ecom_brief = "Build an online store to sell handmade jewelry and accept online orders."
    ecom_pre = preprocess_description(ecom_brief)
    ecom_ext = extract_requirements(ecom_pre)
    ecom_cls = classify_requirements(ecom_ext)
    ecom_val = validate_requirements(ecom_brief, ecom_cls)
    ecom_miss = detect_missing_information(ecom_brief, ecom_ext, ecom_cls)
    ecom_qs = " ".join(
        q["question"].lower()
        for q in generate_clarification_questions(ecom_cls, ecom_val, ecom_miss)["questions"]
    )
    assert "pay for their orders" in ecom_qs
    assert "receive updates about their orders" in ecom_qs

    health_brief = "Build a healthcare clinic portal where patients book appointments and doctors manage patient records."
    h_pre = preprocess_description(health_brief)
    h_ext = extract_requirements(h_pre)
    h_cls = classify_requirements(h_ext)
    h_val = validate_requirements(health_brief, h_cls)
    h_miss = detect_missing_information(health_brief, h_ext, h_cls)
    h_qs = " ".join(
        q["question"].lower()
        for q in generate_clarification_questions(h_cls, h_val, h_miss)["questions"]
    )
    assert "sensitive personal, health, or financial" in h_qs
    assert "receive updates about their orders" in h_qs


def test_pure_deferred_vs_undecided_details_question_generation() -> None:
    # CASE A: Pure deferred scope -> no generic workflow or payment question
    brief_a = "Build a college portal. Payment gateway is not required now. We can add it in the next phase."
    pre_a = preprocess_description(brief_a)
    ext_a = extract_requirements(pre_a)
    cls_a = classify_requirements(ext_a)
    val_a = validate_requirements(brief_a, cls_a)
    miss_a = detect_missing_information(brief_a, ext_a, cls_a)
    qs_a = [
        q["question"].lower()
        for q in generate_clarification_questions(cls_a, val_a, miss_a)["questions"]
    ]
    assert not any("specific outcome or user workflow" in q for q in qs_a)
    assert not any("pay for their orders" in q for q in qs_a)

    # CASE B: Feature requested, details undecided -> single notification-types question
    brief_b = "Build a college portal. Notifications are required, but notification types will be decided later."
    pre_b = preprocess_description(brief_b)
    ext_b = extract_requirements(pre_b)
    cls_b = classify_requirements(ext_b)
    val_b = validate_requirements(brief_b, cls_b)
    miss_b = detect_missing_information(brief_b, ext_b, cls_b)
    qs_b = [
        q["question"].lower()
        for q in generate_clarification_questions(cls_b, val_b, miss_b)["questions"]
    ]
    notif_qs_b = [q for q in qs_b if "notification" in q]
    assert len(notif_qs_b) == 1
    assert "what types of notifications are required" in notif_qs_b[0]


