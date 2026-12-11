from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app.database.repository import (
    add_custom_question,
    create_project,
    update_question_status,
)
from app.database.session import create_db_engine, get_db, init_db
from app.extraction.missing_info import detect_missing_information
from app.forms.form_generator import generate_clarification_form
from app.forms.link_service import generate_shareable_link
from app.generation.question_generator import generate_clarification_questions
from app.main import app


@pytest.fixture()
def client_and_session(tmp_path: Path):
    """Provide a FastAPI TestClient backed by an isolated temporary SQLite database."""
    db_file = tmp_path / "test_friendly_questions.db"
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
    with TestClient(app) as client:
        signup = client.post(
            "/api/v1/auth/signup",
            json={
                "full_name": "Test User",
                "email": "test@example.com",
                "password": "password123",
            },
        )
        client.headers.update({"Authorization": f"Bearer {signup.json()['access_token']}"})
        yield client, session_factory

    app.dependency_overrides.clear()
    test_engine.dispose()


def test_client_friendly_questions_avoid_jargon_and_include_options() -> None:
    description = "Build an e-commerce store to sell handmade jewelry online."
    missing = detect_missing_information(description)
    generated = generate_clarification_questions(missing_info=missing)

    jargon_terms = (
        "gateway",
        "authentication mechanism",
        "authorization architecture",
        "delivery infrastructure",
        "oauth",
        "rbac",
    )
    for q in generated["questions"]:
        lower_q = q["question"].lower()
        for term in jargon_terms:
            assert term not in lower_q

    payment_q = next(
        q for q in generated["questions"] if q["related_category"] == "Payment requirements"
    )
    assert payment_q["question"] == "How would you like customers to pay for their orders?"
    assert payment_q["field_type"] == "Multiple choice"
    assert "UPI" in payment_q["options"]
    assert "Not sure yet" in payment_q["options"]
    assert "Other" in payment_q["options"]


def test_single_and_multiple_choice_other_not_sure_and_additional_details(
    client_and_session,
) -> None:
    client, session_factory = client_and_session
    with session_factory() as db:
        project = create_project(db, "Build an online store.", user_id=1)
        pid = project.id
        q1 = add_custom_question(
            db,
            pid,
            "Who should be able to access the website?",
            field_type="Single choice",
            options=["Anyone visiting the website", "Registered users only", "Not sure yet", "Other"],
        )
        q2 = add_custom_question(
            db,
            pid,
            "How would you like customers to pay for their orders?",
            field_type="Multiple choice",
            options=["UPI", "Credit or debit card", "Not sure yet", "Other"],
        )
        update_question_status(db, pid, q1.id, "Approved")
        update_question_status(db, pid, q2.id, "Approved")
        generate_clarification_form(db, pid)
        _, _ = generate_shareable_link(db, pid)

    token = client.get(f"/api/v1/projects/{pid}/form/link").json()["public_token"]
    public_form = client.get(f"/api/v1/public/forms/{token}").json()
    fqs = public_form["questions"]
    assert fqs[0]["options"] is not None
    assert "Not sure yet" in fqs[0]["options"]

    # Selecting "Other" without other_text must fail
    missing_other = client.post(
        f"/api/v1/public/forms/{token}/submit",
        json={
            "answers": [
                {"question_id": fqs[0]["question_id"], "answer": "Other"},
                {"question_id": fqs[1]["question_id"], "answer": ["UPI"]},
            ]
        },
    )
    assert missing_other.status_code == 400
    assert "other" in missing_other.json()["detail"].lower()

    # Invalid option rejected
    invalid_choice = client.post(
        f"/api/v1/public/forms/{token}/submit",
        json={
            "answers": [
                {"question_id": fqs[0]["question_id"], "answer": "Invalid Choice"},
                {"question_id": fqs[1]["question_id"], "answer": ["UPI"]},
            ]
        },
    )
    assert invalid_choice.status_code == 400

    # Valid submission with "Not sure yet", "Other" + other_text, and additional_details
    valid_submit = client.post(
        f"/api/v1/public/forms/{token}/submit",
        json={
            "answers": [
                {
                    "question_id": fqs[0]["question_id"],
                    "answer": "Not sure yet",
                    "additional_details": "Maybe start public then add accounts later",
                },
                {
                    "question_id": fqs[1]["question_id"],
                    "answer": ["UPI", "Other"],
                    "other_text": "Apple Pay",
                },
            ]
        },
    )
    assert valid_submit.status_code == 201

    responses = client.get(f"/api/v1/projects/{pid}/form/responses").json()["responses"]
    assert "Not sure yet" in responses[0]["answer"]
    assert "Maybe start public" in responses[0]["answer"]
    assert responses[1]["answer"] == "UPI, Other: Apple Pay"
