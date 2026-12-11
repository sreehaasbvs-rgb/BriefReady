from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, sessionmaker

from app.database.repository import (
    add_custom_question,
    create_project,
    update_question_status,
)
from app.database.session import create_db_engine, get_db, init_db
from app.forms.form_generator import generate_clarification_form
from app.main import app
from app.models.project import ClarificationForm


@pytest.fixture()
def client_and_session(tmp_path: Path):
    """Provide a FastAPI TestClient backed by an isolated temporary SQLite database."""
    db_file = tmp_path / "test_shareable_links.db"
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


def _seed_project_with_form(db: Session, description: str, question_text: str) -> int:
    project = create_project(db, description, user_id=1)
    q = add_custom_question(db, project.id, question_text)
    update_question_status(db, project.id, q.id, "Approved")
    generate_clarification_form(db, project.id)
    return project.id


def test_generate_shareable_link_and_public_url(client_and_session, monkeypatch) -> None:
    monkeypatch.setenv("BASE_URL", "http://localhost:8000/")
    client, session_factory = client_and_session
    with session_factory() as db:
        project_id = _seed_project_with_form(
            db, "Build a booking portal.", "Do you need calendar sync?"
        )

    resp = client.post(f"/api/v1/projects/{project_id}/form/link")
    assert resp.status_code == 200
    data = resp.json()

    assert data["project_id"] == project_id
    assert data["is_link_active"] is True
    token = data["public_token"]
    assert len(token) >= 40
    assert not token.isdigit()
    assert token != str(project_id)
    assert not token.startswith(f"{project_id}-")
    assert not token.endswith(f"-{project_id}")
    assert data["public_url"] == f"http://localhost:8000/api/v1/public/forms/{token}"

    # Retrieving existing link reuses the same token without generating a new one
    get_link_resp = client.get(f"/api/v1/projects/{project_id}/form/link")
    assert get_link_resp.status_code == 200
    assert get_link_resp.json()["public_token"] == data["public_token"]

    post_again_resp = client.post(f"/api/v1/projects/{project_id}/form/link")
    assert post_again_resp.status_code == 200
    assert post_again_resp.json()["public_token"] == data["public_token"]


def test_token_uniqueness_across_forms_and_db_constraint(client_and_session) -> None:
    client, session_factory = client_and_session
    with session_factory() as db:
        p1_id = _seed_project_with_form(db, "Project one.", "Question one?")
        p2_id = _seed_project_with_form(db, "Project two.", "Question two?")

    link1 = client.post(f"/api/v1/projects/{p1_id}/form/link").json()
    link2 = client.post(f"/api/v1/projects/{p2_id}/form/link").json()
    assert link1["public_token"] != link2["public_token"]

    # Database uniqueness constraint must reject duplicate tokens
    with session_factory() as db:
        form2 = db.scalars(
            select(ClarificationForm).where(ClarificationForm.project_id == p2_id)
        ).first()
        assert form2 is not None
        form2.public_token = link1["public_token"]
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()


def test_public_form_access_no_auth_and_no_internal_details(client_and_session) -> None:
    client, session_factory = client_and_session
    with session_factory() as db:
        project_a_id = _seed_project_with_form(
            db, "Secret freelancer project A.", "What is your target launch date?"
        )
        project_b_id = _seed_project_with_form(
            db, "Secret freelancer project B.", "Which payment gateway do you prefer?"
        )

    token_a = client.post(f"/api/v1/projects/{project_a_id}/form/link").json()["public_token"]
    token_b = client.post(f"/api/v1/projects/{project_b_id}/form/link").json()["public_token"]

    # No Authorization header or authentication required
    public_resp = client.get(f"/api/v1/public/forms/{token_a}")
    assert public_resp.status_code == 200
    body = public_resp.json()

    assert set(body.keys()) == {"title", "introduction", "questions"}
    assert len(body["questions"]) == 1
    assert body["questions"][0]["question_text"] == "What is your target launch date?"
    assert "project_id" not in body
    assert "form_id" not in body
    assert "id" not in body["questions"][0]
    assert "Secret freelancer project A" not in str(body)

    # Token B only retrieves Project B's form, never Project A's
    public_b = client.get(f"/api/v1/public/forms/{token_b}").json()
    assert public_b["questions"][0]["question_text"] == "Which payment gateway do you prefer?"


def test_invalid_token_returns_404(client_and_session) -> None:
    client, _ = client_and_session
    resp = client.get("/api/v1/public/forms/nonexistent-invalid-token-12345")
    assert resp.status_code == 404


def test_deactivated_link_rejected(client_and_session) -> None:
    client, session_factory = client_and_session
    with session_factory() as db:
        project_id = _seed_project_with_form(
            db, "Build a web portal.", "Do you need user accounts?"
        )

    token = client.post(f"/api/v1/projects/{project_id}/form/link").json()["public_token"]
    deact_resp = client.patch(f"/api/v1/projects/{project_id}/form/link/deactivate")
    assert deact_resp.status_code == 200

    assert client.get(f"/api/v1/public/forms/{token}").status_code == 410
    assert client.get(f"/api/v1/projects/{project_id}/form/link").status_code == 410


def test_expired_link_rejected(client_and_session) -> None:
    client, session_factory = client_and_session
    with session_factory() as db:
        project_id = _seed_project_with_form(
            db, "Build a SaaS app.", "Do you need SSO?"
        )

    link_data = client.post(
        f"/api/v1/projects/{project_id}/form/link",
        json={"expires_in_days": 7},
    ).json()
    token = link_data["public_token"]
    assert link_data["link_expires_at"] is not None

    # Force expiration in DB to simulate an expired link
    with session_factory() as db:
        form = db.scalars(
            select(ClarificationForm).where(ClarificationForm.project_id == project_id)
        ).first()
        assert form is not None
        form.link_expires_at = datetime.now(timezone.utc) - timedelta(minutes=5)
        db.commit()

    assert client.get(f"/api/v1/public/forms/{token}").status_code == 410
    assert client.get(f"/api/v1/projects/{project_id}/form/link").status_code == 410
