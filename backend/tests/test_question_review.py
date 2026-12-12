from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session, sessionmaker

from app.classification.classifier import classify_requirements
from app.database.repository import (
    create_project,
    save_clarification_questions,
)
from app.database.session import create_db_engine, get_db, init_db
from app.extraction.extractor import extract_requirements
from app.extraction.missing_info import detect_missing_information
from app.generation.question_generator import generate_clarification_questions
from app.main import app
from app.nlp.preprocessing import preprocess_description
from app.validation.validator import validate_requirements


@pytest.fixture()
def client_and_session(tmp_path: Path):
    """Provide a FastAPI TestClient backed by an isolated temporary SQLite database."""
    db_file = tmp_path / "test_question_review.db"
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
        client.test_user_id = signup.json()["user"]["id"]
        yield client, session_factory

    app.dependency_overrides.clear()
    test_engine.dispose()


def _seed_project_with_questions(db: Session, description: str, user_id: int = 1) -> int:
    project = create_project(db, description, user_id=user_id)
    extracted = extract_requirements(preprocess_description(description))
    classified = classify_requirements(extracted)
    validated = validate_requirements(description, classified)
    missing = detect_missing_information(description, extracted, classified)
    generated = generate_clarification_questions(classified, validated, missing)
    save_clarification_questions(db, project.id, generated["questions"])
    return project.id


def test_retrieve_generated_questions(client_and_session) -> None:
    client, session_factory = client_and_session
    with session_factory() as db:
        project_id = _seed_project_with_questions(
            db, "Build an e-commerce store. Make it modern and nice."
        )

    response = client.get(f"/api/v1/projects/{project_id}/questions")
    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0
    assert all(item["project_id"] == project_id for item in data)
    assert all(item["status"] == "Pending" for item in data)


def test_edit_question_text(client_and_session) -> None:
    client, session_factory = client_and_session
    with session_factory() as db:
        project_id = _seed_project_with_questions(db, "Make it modern and nice.")

    questions = client.get(f"/api/v1/projects/{project_id}/questions").json()
    question_id = questions[0]["id"]

    updated_text = "Which visual design style and color palette do you prefer?"
    response = client.patch(
        f"/api/v1/projects/{project_id}/questions/{question_id}",
        json={"question_text": updated_text},
    )
    assert response.status_code == 200
    assert response.json()["question_text"] == updated_text

    # Verify persistence across requests
    fetched = client.get(f"/api/v1/projects/{project_id}/questions").json()
    assert any(q["id"] == question_id and q["question_text"] == updated_text for q in fetched)


def test_add_custom_question_and_prevent_duplicates(client_and_session) -> None:
    client, session_factory = client_and_session
    with session_factory() as db:
        project_id = create_project(db, "Build a booking portal.", user_id=1).id

    payload = {
        "question_text": "Do you need calendar sync with Google Calendar?",
        "reason": "Clarify external calendar integration.",
    }
    create_resp = client.post(f"/api/v1/projects/{project_id}/questions", json=payload)
    assert create_resp.status_code == 201
    created = create_resp.json()
    assert created["question_text"] == payload["question_text"]
    assert created["status"] == "Pending"

    dup_resp = client.post(f"/api/v1/projects/{project_id}/questions", json=payload)
    assert dup_resp.status_code == 400
    assert "duplicate" in dup_resp.json()["detail"].lower()


def test_approve_reject_and_retrieve_approved_questions(client_and_session) -> None:
    client, session_factory = client_and_session
    with session_factory() as db:
        project_id = _seed_project_with_questions(
            db, "Build an e-commerce store to sell books."
        )

    questions = client.get(f"/api/v1/projects/{project_id}/questions").json()
    assert len(questions) >= 2
    q1_id = questions[0]["id"]
    q2_id = questions[1]["id"]

    approve_resp = client.patch(
        f"/api/v1/projects/{project_id}/questions/{q1_id}/status",
        json={"status": "Approved"},
    )
    assert approve_resp.status_code == 200
    assert approve_resp.json()["status"] == "Approved"

    reject_resp = client.patch(
        f"/api/v1/projects/{project_id}/questions/{q2_id}/status",
        json={"status": "Rejected"},
    )
    assert reject_resp.status_code == 200
    assert reject_resp.json()["status"] == "Rejected"

    approved_resp = client.get(f"/api/v1/projects/{project_id}/questions/approved")
    assert approved_resp.status_code == 200
    approved_list = approved_resp.json()
    assert len(approved_list) == 1
    assert approved_list[0]["id"] == q1_id
    assert approved_list[0]["status"] == "Approved"


def test_delete_question(client_and_session) -> None:
    client, session_factory = client_and_session
    with session_factory() as db:
        project_id = _seed_project_with_questions(db, "Make it modern and nice.")

    questions = client.get(f"/api/v1/projects/{project_id}/questions").json()
    question_id = questions[0]["id"]

    del_resp = client.delete(f"/api/v1/projects/{project_id}/questions/{question_id}")
    assert del_resp.status_code == 200

    remaining = client.get(f"/api/v1/projects/{project_id}/questions").json()
    assert all(q["id"] != question_id for q in remaining)


def test_validation_and_cross_project_isolation(client_and_session) -> None:
    client, session_factory = client_and_session
    with session_factory() as db:
        project_a_id = _seed_project_with_questions(db, "Make it modern and nice.")
        project_b_id = create_project(db, "Build a simple portfolio.", user_id=1).id

    questions_a = client.get(f"/api/v1/projects/{project_a_id}/questions").json()
    q_a_id = questions_a[0]["id"]

    # Reject empty/whitespace question text
    empty_add = client.post(
        f"/api/v1/projects/{project_a_id}/questions",
        json={"question_text": "   "},
    )
    assert empty_add.status_code == 422

    empty_edit = client.patch(
        f"/api/v1/projects/{project_a_id}/questions/{q_a_id}",
        json={"question_text": "   "},
    )
    assert empty_edit.status_code == 422

    # Reject invalid status
    bad_status = client.patch(
        f"/api/v1/projects/{project_a_id}/questions/{q_a_id}/status",
        json={"status": "Archived"},
    )
    assert bad_status.status_code == 422

    # Non-existent project ID
    assert client.get("/api/v1/projects/99999/questions").status_code == 404

    # Cross-project modification must be blocked
    cross_edit = client.patch(
        f"/api/v1/projects/{project_b_id}/questions/{q_a_id}",
        json={"question_text": "Tampered question?"},
    )
    assert cross_edit.status_code == 404

    cross_status = client.patch(
        f"/api/v1/projects/{project_b_id}/questions/{q_a_id}/status",
        json={"status": "Approved"},
    )
    assert cross_status.status_code == 404

    cross_delete = client.delete(f"/api/v1/projects/{project_b_id}/questions/{q_a_id}")
    assert cross_delete.status_code == 404


def test_approve_all_questions(client_and_session) -> None:
    client, session_factory = client_and_session
    with session_factory() as db:
        project_id = _seed_project_with_questions(
            db, "Build an e-commerce store. Make it modern and fast."
        )

    initial = client.get(f"/api/v1/projects/{project_id}/questions").json()
    assert len(initial) >= 2
    assert all(q["status"] == "Pending" for q in initial)

    bulk_resp = client.patch(
        f"/api/v1/projects/{project_id}/questions/status",
        json={"status": "Approved"},
    )
    assert bulk_resp.status_code == 200
    updated = bulk_resp.json()
    assert len(updated) == len(initial)
    assert all(q["status"] == "Approved" for q in updated)

    approved_resp = client.get(f"/api/v1/projects/{project_id}/questions/approved")
    assert approved_resp.status_code == 200
    assert len(approved_resp.json()) == len(initial)

    bad_bulk = client.patch(
        f"/api/v1/projects/{project_id}/questions/status",
        json={"status": "Archived"},
    )
    assert bad_bulk.status_code == 422


def test_question_priority_update_sorts_approved_high_first(client_and_session) -> None:
    client, session_factory = client_and_session
    with session_factory() as db:
        project = create_project(db, "Build a client portal.", user_id=1)
        project_id = project.id

    q1 = client.post(
        f"/api/v1/projects/{project_id}/questions",
        json={"question_text": "Do you have a domain name?", "priority": "Low"},
    ).json()
    q2 = client.post(
        f"/api/v1/projects/{project_id}/questions",
        json={"question_text": "What brand colors do you prefer?", "priority": "Medium"},
    ).json()
    q3 = client.post(
        f"/api/v1/projects/{project_id}/questions",
        json={"question_text": "Who needs login access?", "priority": "High"},
    ).json()

    bulk_approve = client.patch(
        f"/api/v1/projects/{project_id}/questions/status",
        json={"status": "Approved"},
    )
    assert bulk_approve.status_code == 200

    approved = client.get(f"/api/v1/projects/{project_id}/questions/approved").json()
    assert [q["id"] for q in approved] == [q3["id"], q2["id"], q1["id"]]

    promoted = client.patch(
        f"/api/v1/projects/{project_id}/questions/{q1['id']}/priority",
        json={"priority": "High"},
    )
    assert promoted.status_code == 200
    assert promoted.json()["priority"] == "High"

    relisted = client.get(f"/api/v1/projects/{project_id}/questions/approved").json()
    assert [q["id"] for q in relisted] == [q1["id"], q3["id"], q2["id"]]
