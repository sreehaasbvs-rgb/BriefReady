from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app.database.session import create_db_engine, get_db, init_db
from app.main import app
from app.nlp.reply_analysis import analyze_client_reply


@pytest.fixture()
def client(tmp_path: Path):
    """Provide a FastAPI TestClient backed by an isolated temporary SQLite database."""
    db_file = tmp_path / "test_conditional_evasive.db"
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
            "full_name": "Test Analyst",
            "email": "analyst_r3f2@example.com",
            "password": "password123",
        },
    )
    assert resp.status_code == 201
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


def test_reply_analysis_distinguishes_all_six_non_unconditional_categories() -> None:
    vague = analyze_client_reply(
        "What visual style would you like?",
        "Make it modern and nice.",
    )
    assert vague["reply_type"] == "vague"
    assert vague["is_unconditional"] is False
    assert vague["follow_up_needed"] is True

    evasive = analyze_client_reply(
        "How would you like customers to pay?",
        "Ask my partner, we will see.",
    )
    assert evasive["reply_type"] == "evasive"
    assert evasive["is_unconditional"] is False
    assert evasive["follow_up_needed"] is True

    conditional = analyze_client_reply(
        "Would you like online payments?",
        "Yes, if it fits within our initial budget.",
    )
    assert conditional["reply_type"] == "conditional_approval"
    assert conditional["is_unconditional"] is False
    assert conditional["condition_text"] is not None
    assert "budget" in conditional["condition_text"].lower()

    deferred_en = analyze_client_reply(
        "Do you need analytics?",
        "We will add analytics in phase 2 after launch.",
    )
    assert deferred_en["reply_type"] == "deferred"
    assert deferred_en["is_unconditional"] is False

    deferred_hi = analyze_client_reply(
        "How would you like customers to pay?",
        "Payment gateway baad mein add karenge.",
    )
    assert deferred_hi["reply_type"] == "deferred"
    assert deferred_hi["is_unconditional"] is False

    partial = analyze_client_reply(
        "Which payment methods do you want?",
        "Only UPI for now, no cards.",
    )
    assert partial["reply_type"] == "partial_approval"
    assert partial["is_unconditional"] is False
    assert "upi" in (partial["approved_part"] or "").lower()
    assert "cards" in (partial["excluded_part"] or "").lower()

    contradictory = analyze_client_reply(
        "Who should be able to access the website?",
        "No login needed, guest checkout only.",
        original_description="Users must register and log in with email to place orders.",
    )
    assert contradictory["reply_type"] == "contradictory"
    assert contradictory["is_unconditional"] is False
    assert contradictory["contradiction_detail"] is not None

    confirmed = analyze_client_reply(
        "How would you like customers to pay?",
        "UPI and Credit or debit card",
    )
    assert confirmed["reply_type"] == "confirmed"
    assert confirmed["is_unconditional"] is True
    assert confirmed["follow_up_needed"] is False


def test_reanalysis_and_report_prevent_false_confirmation_of_evasive_conditional_deferred_contradictory(
    client: TestClient,
) -> None:
    headers = _auth_headers(client)
    brief = (
        "Build a website for our store. Users must register with email before ordering. "
        "Customers should see products and place orders."
    )
    analyze_resp = client.post(
        "/api/v1/projects/analyze",
        json={"project_name": "Reply Detection Store", "description": brief},
        headers=headers,
    )
    assert analyze_resp.status_code == 200
    analysis = analyze_resp.json()
    project_id = analysis["project_id"]

    # Reject initial AI questions so the form contains our 6 Short text test questions,
    # ensuring all 6 reply types are submitted to compatible Short text fields.
    initial_q_list = client.get(f"/api/v1/projects/{project_id}/questions", headers=headers).json()
    for q in initial_q_list:
        client.patch(
            f"/api/v1/projects/{project_id}/questions/{q['id']}/status",
            json={"status": "Rejected"},
            headers=headers,
        )

    custom_questions = [
        ("How should customers pay for orders?", "Short text"),
        ("What visual style do you prefer?", "Short text"),
        ("Do you need an admin dashboard for updates?", "Short text"),
        ("Who should access the ordering area?", "Short text"),
        ("When would you like to launch?", "Short text"),
        ("Which payment gateway should we integrate?", "Short text"),
    ]
    for q_text, f_type in custom_questions:
        add_resp = client.post(
            f"/api/v1/projects/{project_id}/questions",
            json={
                "question_text": q_text,
                "reason": "Clarify scope",
                "field_type": f_type,
                "priority": "High",
            },
            headers=headers,
        )
        assert add_resp.status_code == 201
        qid = add_resp.json()["id"]
        client.patch(
            f"/api/v1/projects/{project_id}/questions/{qid}/status",
            json={"status": "Approved"},
            headers=headers,
        )

    assert client.post(f"/api/v1/projects/{project_id}/form", headers=headers).status_code == 201
    token = client.post(f"/api/v1/projects/{project_id}/form/link", headers=headers).json()["public_token"]
    form_questions = client.get(f"/api/v1/public/forms/{token}").json()["questions"]

    answers_payload = []
    for fq in form_questions:
        qt = fq["question_text"].lower()
        if "pay for orders" in qt:
            ans = "Only UPI for now, no cards."
        elif "visual style" in qt:
            ans = "Make it modern and nice."
        elif "admin dashboard" in qt:
            ans = "Yes, if budget permits."
        elif "access" in qt:
            ans = "No login needed, guest checkout only."
        elif "launch" in qt:
            ans = "Ask my co-founder, we will see."
        else:
            ans = "Payment gateway baad mein add karenge."
        answers_payload.append({"question_id": fq["question_id"], "answer": ans})

    submit_resp = client.post(
        f"/api/v1/public/forms/{token}/submit",
        json={"answers": answers_payload},
    )
    assert submit_resp.status_code == 201

    re_resp = client.post(f"/api/v1/projects/{project_id}/reanalyze", headers=headers)
    assert re_resp.status_code == 200
    reanalysis = re_resp.json()

    reply_types = {
        ref["reply_classification"]["reply_type"]
        for ref in reanalysis["client_response_references"]
    }
    assert {
        "partial_approval",
        "vague",
        "conditional_approval",
        "contradictory",
        "evasive",
        "deferred",
    } <= reply_types

    # Vague, evasive, conditional, and contradictory answers must NOT be marked Confirmed by Client
    confirmed_text = " ".join(
        item["statement"].lower() for item in reanalysis["newly_confirmed_requirements"]
    )
    assert "modern and nice" not in confirmed_text
    assert "budget permits" not in confirmed_text
    assert "co-founder" not in confirmed_text
    assert "guest checkout" not in confirmed_text

    # Execution report must keep unresolved/conditional/contradictory decisions pending
    rep_resp = client.post(
        f"/api/v1/projects/{project_id}/report",
        json={"project_name": "Reply Detection Store"},
        headers=headers,
    )
    assert rep_resp.status_code == 201
    report = rep_resp.json()["report"]
    unanswered = report["unresolved_decisions"]["unanswered_questions"]
    assert len(unanswered) >= 4
