from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session, sessionmaker

from app.database.repository import (
    add_custom_question,
    create_project,
    update_question_status,
)
from app.database.session import create_db_engine, get_db, init_db
from app.forms.form_generator import ALLOWED_FIELD_TYPES, determine_field_type
from app.main import app


@pytest.fixture()
def client_and_session(tmp_path: Path):
    """Provide a FastAPI TestClient backed by an isolated temporary SQLite database."""
    db_file = tmp_path / "test_forms.db"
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


def _seed_project_with_mixed_questions(db: Session) -> dict[str, int]:
    project = create_project(db, "Build an online booking platform for yoga classes.", user_id=1)
    q_approved_yn = add_custom_question(db, project.id, "Do you need user accounts?")
    q_approved_long = add_custom_question(
        db, project.id, "Please describe the booking workflow in more detail?"
    )
    q_pending = add_custom_question(db, project.id, "Which hosting provider do you prefer?")
    q_rejected = add_custom_question(db, project.id, "Do you need blockchain support?")

    update_question_status(db, project.id, q_approved_yn.id, "Approved")
    update_question_status(db, project.id, q_approved_long.id, "Approved")
    update_question_status(db, project.id, q_rejected.id, "Rejected")

    return {
        "project_id": project.id,
        "approved_yn_id": q_approved_yn.id,
        "approved_long_id": q_approved_long.id,
        "pending_id": q_pending.id,
        "rejected_id": q_rejected.id,
    }


def test_generate_form_includes_only_approved_questions(client_and_session) -> None:
    client, session_factory = client_and_session
    with session_factory() as db:
        ids = _seed_project_with_mixed_questions(db)

    resp = client.post(f"/api/v1/projects/{ids['project_id']}/form")
    assert resp.status_code == 201
    data = resp.json()

    assert data["project_id"] == ids["project_id"]
    assert data["project_description"] == "Build an online booking platform for yoga classes."
    assert data["status"] == "active"
    assert data["title"]
    assert data["introduction"]
    assert data["created_at"]

    question_ids = [q["clarification_question_id"] for q in data["questions"]]
    assert question_ids == [ids["approved_yn_id"], ids["approved_long_id"]]
    assert ids["pending_id"] not in question_ids
    assert ids["rejected_id"] not in question_ids


def test_answer_field_types() -> None:
    assert determine_field_type("Do you need user accounts?") == "Yes/No"
    assert (
        determine_field_type("Please describe the booking workflow in more detail?")
        == "Long text"
    )
    assert determine_field_type("What is your target launch date?") == "Short text"
    assert (
        determine_field_type("Which payment provider do you prefer?", options=["Stripe", "PayPal"])
        == "Single choice"
    )
    assert (
        determine_field_type(
            "Which channels should send notifications?", options=["Email", "SMS"]
        )
        == "Multiple choice"
    )
    for field_type in ALLOWED_FIELD_TYPES:
        assert field_type in {"Short text", "Long text", "Single choice", "Multiple choice", "Yes/No"}


def test_retrieve_existing_form_and_persistence(client_and_session) -> None:
    client, session_factory = client_and_session
    with session_factory() as db:
        ids = _seed_project_with_mixed_questions(db)

    create_resp = client.post(f"/api/v1/projects/{ids['project_id']}/form")
    assert create_resp.status_code == 201
    created = create_resp.json()

    get_resp = client.get(f"/api/v1/projects/{ids['project_id']}/form")
    assert get_resp.status_code == 200
    fetched = get_resp.json()

    assert fetched["form_id"] == created["form_id"]
    assert fetched["project_id"] == ids["project_id"]
    assert len(fetched["questions"]) == 2
    assert fetched["questions"][0]["field_type"] == "Yes/No"
    assert fetched["questions"][1]["field_type"] == "Long text"


def test_invalid_project_id_and_missing_form(client_and_session) -> None:
    client, _ = client_and_session

    assert client.post("/api/v1/projects/99999/form").status_code == 404
    assert client.get("/api/v1/projects/99999/form").status_code == 404


def test_project_with_no_approved_questions_rejected(client_and_session) -> None:
    client, session_factory = client_and_session
    with session_factory() as db:
        project = create_project(db, "Build a simple blog.", user_id=1)
        project_id = project.id
        q_pending = add_custom_question(db, project_id, "Do you need comments?")
        q_rejected = add_custom_question(db, project_id, "Do you need ads?")
        update_question_status(db, project_id, q_rejected.id, "Rejected")
        assert q_pending.status == "Pending"

    resp = client.post(f"/api/v1/projects/{project_id}/form")
    assert resp.status_code == 400
    assert "approved" in resp.json()["detail"].lower()


def test_duplicate_active_form_prevented(client_and_session) -> None:
    client, session_factory = client_and_session
    with session_factory() as db:
        ids = _seed_project_with_mixed_questions(db)

    first = client.post(f"/api/v1/projects/{ids['project_id']}/form")
    assert first.status_code == 201

    second = client.post(f"/api/v1/projects/{ids['project_id']}/form")
    assert second.status_code == 400
    assert "already exists" in second.json()["detail"].lower()


def test_high_priority_questions_ordered_first_in_form_and_public_link(client_and_session) -> None:
    client, session_factory = client_and_session
    with session_factory() as db:
        project = create_project(db, "Build an online marketplace.", user_id=1)
        q_low = add_custom_question(
            db, project.id, "Do you already have a domain name?", priority="Low"
        )
        q_medium = add_custom_question(
            db, project.id, "What color palette do you prefer?", priority="Medium"
        )
        q_high = add_custom_question(
            db, project.id, "Which payment gateway should be integrated?", priority="High"
        )
        update_question_status(db, project.id, q_low.id, "Approved")
        update_question_status(db, project.id, q_medium.id, "Approved")
        update_question_status(db, project.id, q_high.id, "Approved")
        project_id = project.id
        q_low_id = q_low.id
        q_medium_id = q_medium.id
        q_high_id = q_high.id

    form_resp = client.post(f"/api/v1/projects/{project_id}/form")
    assert form_resp.status_code == 201
    questions = form_resp.json()["questions"]
    assert [q["clarification_question_id"] for q in questions] == [
        q_high_id,
        q_medium_id,
        q_low_id,
    ]
    assert [q["priority"] for q in questions] == ["High", "Medium", "Low"]
    assert [q["display_order"] for q in questions] == [1, 2, 3]

    link_resp = client.post(f"/api/v1/projects/{project_id}/form/link")
    assert link_resp.status_code == 200
    token = link_resp.json()["public_token"]

    public_resp = client.get(f"/api/v1/public/forms/{token}")
    assert public_resp.status_code == 200
    public_questions = public_resp.json()["questions"]
    assert [q["priority"] for q in public_questions] == ["High", "Medium", "Low"]
    assert [q["display_order"] for q in public_questions] == [1, 2, 3]
