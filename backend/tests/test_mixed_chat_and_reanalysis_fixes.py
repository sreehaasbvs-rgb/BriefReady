from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app.database.session import create_db_engine, get_db, init_db
from app.extraction.extractor import extract_requirements
from app.forms.response_service import split_answer_clauses
from app.main import app
from app.nlp.preprocessing import derive_project_title, preprocess_description
from app.services.reanalysis_service import interpret_answer_in_context


@pytest.fixture()
def client(tmp_path: Path):
    """Provide an authenticated FastAPI TestClient backed by an isolated SQLite DB."""
    db_file = tmp_path / "test_mixed_chat_reanalysis.db"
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
                "full_name": "EndToEnd Tester",
                "email": "e2e-fixes@example.com",
                "password": "password123",
            },
        )
        test_client.headers.update(
            {"Authorization": f"Bearer {signup.json()['access_token']}"}
        )
        yield test_client

    app.dependency_overrides.clear()
    test_engine.dispose()


def test_chat_timestamp_and_greeting_stripping_across_pipeline(client: TestClient) -> None:
    raw_chat = (
        "[09:15:30 AM] Ravi Kumar: bro good morning\n"
        "[09:16 am] Ravi Kumar: 🙏👍\n"
        "[09:17 PM] Ravi Kumar: hi team\n"
        "[09:18] Client: namaste\n"
        "[09:19:05 AM] Ravi Kumar: Customers need online food ordering and UPI payments.\n"
        "[09:20] Ravi Kumar: Deploy on AWS with HTTPS encryption."
    )

    pre = preprocess_description(raw_chat)
    cleaned_lower = pre["cleaned_text"].lower()
    assert "[09:" not in cleaned_lower
    assert "ravi kumar" not in cleaned_lower
    assert "good morning" not in cleaned_lower
    assert "hi team" not in cleaned_lower
    assert "namaste" not in cleaned_lower

    derived_title = derive_project_title(raw_chat)
    assert derived_title.startswith("Customers need online food ordering")
    assert "[09:" not in derived_title

    analyze_resp = client.post("/api/v1/projects/analyze", json={"description": raw_chat})
    assert analyze_resp.status_code == 200
    analysis = analyze_resp.json()
    project_id = analysis["project_id"]
    assert "[09:" not in analysis["project_name"]
    assert "bro good morning" not in analysis["project_name"].lower()

    report_resp = client.post(f"/api/v1/projects/{project_id}/report")
    assert report_resp.status_code == 201
    report = report_resp.json()["report"]

    overview_summary = report["project_overview"]["summary"].lower()
    assert "[09:" not in overview_summary
    assert "bro good morning" not in overview_summary
    assert "namaste" not in overview_summary

    for infra in report["technical_requirements"]["infrastructure_and_deployment"]:
        assert "[09:" not in infra["statement"]
        assert "ravi kumar:" not in infra["statement"].lower()

    for task in report["development_tasks"]:
        assert "[09:" not in task["description"]
        assert "ravi kumar:" not in task["description"].lower()
        assert "good morning" not in task["description"].lower()


def test_mid_thread_cod_and_platform_retractions(client: TestClient) -> None:
    chat = (
        "[10:00 AM] Client: Build Android and iOS mobile apps.\n"
        "[10:01 AM] Client: Customers can pay via UPI or cash on delivery.\n"
        "[10:02 AM] Client: Sorry change that, skip cash on delivery.\n"
        "[10:03 AM] Client: Actually no iOS for now, instead focus on Android only."
    )
    pre = preprocess_description(chat)
    ext = extract_requirements(pre)
    all_stmts = " | ".join(r["statement"].lower() for r in ext["requirements"])

    assert "upi" in all_stmts
    assert "android" in all_stmts
    assert "cash on delivery" not in all_stmts
    assert "ios" not in all_stmts

    analyze_resp = client.post(
        "/api/v1/projects/analyze",
        json={"project_name": "Grocery App", "description": chat},
    )
    assert analyze_resp.status_code == 200
    pid = analyze_resp.json()["project_id"]

    report_resp = client.post(f"/api/v1/projects/{pid}/report")
    assert report_resp.status_code == 201
    report = report_resp.json()["report"]

    integration_stmts = " | ".join(
        i["statement"].lower()
        for i in report["technical_requirements"]["integrations_and_data"]
    )
    assert "upi" in integration_stmts
    assert "cash on delivery" not in integration_stmts

    func_stmts = " | ".join(r["statement"].lower() for r in report["functional_requirements"])
    assert "ios" not in func_stmts
    assert "cash on delivery" not in func_stmts


def _get_or_create_question(
    client: TestClient,
    pid: int,
    question_text: str,
    *,
    field_type: str = "Short text",
    options: list[str] | None = None,
) -> dict:
    existing = client.get(f"/api/v1/projects/{pid}/questions").json()
    for q in existing:
        if q["question_text"].strip().lower() == question_text.strip().lower():
            return q
    payload: dict = {"question_text": question_text, "field_type": field_type}
    if options is not None:
        payload["options"] = options
    resp = client.post(f"/api/v1/projects/{pid}/questions", json=payload)
    assert resp.status_code == 201, resp.text
    return resp.json()


def test_clause_level_conditional_routing_and_rejected_exclusion(client: TestClient) -> None:
    parsed = split_answer_clauses(
        "Email (Details: WhatsApp tracking can be added only if it fits inside our budget)"
    )
    assert parsed["substantive_clauses"] == ["Email"]
    assert parsed["conditional_clauses"] == [
        "WhatsApp tracking can be added only if it fits inside our budget"
    ]

    brief = (
        "Build a delivery web portal with customer accounts. "
        "Make it look attractive. "
        "Support fast delivery and online ordering."
    )
    pid = client.post(
        "/api/v1/projects/analyze",
        json={"project_name": "Conditional Routing Shop", "description": brief},
    ).json()["project_id"]

    # Add or reuse notification + custom rejectable questions
    notif_q = _get_or_create_question(
        client,
        pid,
        "How would you like customers to receive updates about their orders?",
        field_type="Multiple choice",
        options=["Email", "SMS", "WhatsApp", "Not sure yet", "Other"],
    )
    rejected_custom_q = _get_or_create_question(
        client,
        pid,
        "Do you need cryptocurrency wallet payouts?",
        field_type="Yes/No",
    )

    questions = client.get(f"/api/v1/projects/{pid}/questions").json()
    visual_q = next(q for q in questions if "visual style" in q["question_text"].lower())
    # Approve visual + notif + one gap question, reject cryptocurrency question + remaining gaps
    approved_ids = {notif_q["id"], visual_q["id"]}
    extra_gap_q = next(
        (q for q in questions if q["id"] not in approved_ids and q["id"] != rejected_custom_q["id"]),
        None,
    )
    if extra_gap_q:
        approved_ids.add(extra_gap_q["id"])

    for q in questions:
        status_val = "Approved" if q["id"] in approved_ids else "Rejected"
        client.patch(
            f"/api/v1/projects/{pid}/questions/{q['id']}/status",
            json={"status": status_val},
        )

    client.post(f"/api/v1/projects/{pid}/form")
    token = client.post(f"/api/v1/projects/{pid}/form/link").json()["public_token"]
    fqs = client.get(f"/api/v1/public/forms/{token}").json()["questions"]

    answers = []
    for fq in fqs:
        if fq["question_text"] == notif_q["question_text"]:
            answers.append(
                {
                    "question_id": fq["question_id"],
                    "answer": ["Email"],
                    "additional_details": "WhatsApp tracking can be added only if it fits inside our budget",
                }
            )
        elif fq["question_text"] == visual_q["question_text"]:
            answers.append({"question_id": fq["question_id"], "answer": "Warm and welcoming"})
        elif fq["field_type"] == "Multiple choice" and fq.get("options"):
            answers.append({"question_id": fq["question_id"], "answer": ["Not sure yet"]})
        elif fq["field_type"] == "Single choice" and fq.get("options"):
            answers.append({"question_id": fq["question_id"], "answer": "Not sure yet"})
        else:
            answers.append({"question_id": fq["question_id"], "answer": "Not sure yet"})

    sub_resp = client.post(f"/api/v1/public/forms/{token}/submit", json={"answers": answers})
    assert sub_resp.status_code == 201

    reanalysis = client.post(f"/api/v1/projects/{pid}/reanalyze").json()
    confirmed_stmts = " | ".join(
        item["statement"].lower() for item in reanalysis["newly_confirmed_requirements"]
    )
    assert "email" in confirmed_stmts
    assert "whatsapp" not in confirmed_stmts

    report = client.post(f"/api/v1/projects/{pid}/report").json()["report"]

    # Conditional WhatsApp clause must NOT become a confirmed integration
    integration_stmts = " | ".join(
        i["statement"].lower()
        for i in report["technical_requirements"]["integrations_and_data"]
    )
    assert "whatsapp" not in integration_stmts

    # Pending Client Decisions must include the conditional WhatsApp topic and 'Not sure yet' topic
    pending_questions_text = " | ".join(
        (q.get("question") or q.get("statement") or "").lower()
        for q in report["unresolved_decisions"]["unanswered_questions"]
    )
    assert "whatsapp tracking can be added only if it fits inside our budget" in pending_questions_text
    if extra_gap_q:
        assert extra_gap_q["question_text"].lower() in pending_questions_text

    # Rejected question must NEVER appear in Section 7 Pending Client Decisions
    all_pending_combined = pending_questions_text + " | " + " | ".join(
        m.get("description", "").lower()
        for m in report["unresolved_decisions"]["missing_decisions"]
    )
    assert "cryptocurrency wallet" not in all_pending_combined

    # Visual style direction must route cleanly to UI/UX Requirements, NOT Infrastructure
    ui_stmts = " | ".join(u["requirement"].lower() for u in report["ui_and_design_requirements"])
    assert "warm and welcoming" in ui_stmts
    infra_stmts = " | ".join(
        i["statement"].lower()
        for i in report["technical_requirements"]["infrastructure_and_deployment"]
    )
    assert "warm and welcoming" not in infra_stmts


def test_semantic_mapping_for_yes_answers_never_outputs_raw_yes(client: TestClient) -> None:
    stmt, cat, is_excl = interpret_answer_in_context(
        "Will the platform handle sensitive personal, health, or financial information?",
        "Yes (Details: Store customer phone numbers and UPI transaction logs)",
    )
    assert cat == "Non-functional"
    assert not is_excl
    assert not stmt.lower().startswith("yes")
    assert "handle sensitive personal and financial information" in stmt.lower()
    assert "Store customer phone numbers and UPI transaction logs" in stmt

    brief = "Build an online store on AWS. Make it modern and nice."
    pid = client.post(
        "/api/v1/projects/analyze",
        json={"project_name": "Semantic Yes Shop", "description": brief},
    ).json()["project_id"]

    sensitive_q = _get_or_create_question(
        client,
        pid,
        "Will the platform handle sensitive personal, health, or financial information?",
        field_type="Yes/No",
    )
    questions = client.get(f"/api/v1/projects/{pid}/questions").json()
    visual_q = next(q for q in questions if "visual style" in q["question_text"].lower())

    for q in questions:
        status_val = "Approved" if q["id"] in {sensitive_q["id"], visual_q["id"]} else "Rejected"
        client.patch(
            f"/api/v1/projects/{pid}/questions/{q['id']}/status",
            json={"status": status_val},
        )

    client.post(f"/api/v1/projects/{pid}/form")
    token = client.post(f"/api/v1/projects/{pid}/form/link").json()["public_token"]
    fqs = client.get(f"/api/v1/public/forms/{token}").json()["questions"]

    answers = []
    for fq in fqs:
        if fq["question_text"] == sensitive_q["question_text"]:
            answers.append(
                {
                    "question_id": fq["question_id"],
                    "answer": True,
                    "additional_details": "Store customer phone numbers and UPI transaction logs",
                }
            )
        else:
            answers.append({"question_id": fq["question_id"], "answer": "Clean and minimalist"})

    assert client.post(f"/api/v1/public/forms/{token}/submit", json={"answers": answers}).status_code == 201
    assert client.post(f"/api/v1/projects/{pid}/reanalyze").status_code == 200
    report = client.post(f"/api/v1/projects/{pid}/report").json()["report"]

    # Section 2 (functional_requirements / features_to_implement) and T-04/roadmap must NOT show raw "Yes (Details: ...)"
    for feat in report["features_to_implement"]:
        assert not feat["feature"].lower().startswith("yes (details:")
    for func in report["functional_requirements"]:
        assert not func["statement"].lower().startswith("yes (details:")
    for task in report["development_tasks"]:
        assert "yes (details:" not in task["description"].lower()

    # Security / NFR should capture the semantic sensitive-data statement cleanly
    sec_stmts = " | ".join(
        s["statement"].lower()
        for s in report["technical_requirements"]["security_requirements"]
    )
    assert "sensitive personal and financial information" in sec_stmts

    # Visual style must be in UI/UX Requirements and NOT in Infrastructure & Deployment
    ui_stmts = " | ".join(u["requirement"].lower() for u in report["ui_and_design_requirements"])
    infra_stmts = " | ".join(
        i["statement"].lower()
        for i in report["technical_requirements"]["infrastructure_and_deployment"]
    )
    assert "clean and minimalist" in ui_stmts
    assert "clean and minimalist" not in infra_stmts
