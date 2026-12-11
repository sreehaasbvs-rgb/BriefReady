from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from app.database.repository import (
    add_custom_question,
    create_project,
    update_question_status,
)
from app.database.session import create_db_engine, get_db, init_db
from app.forms.form_generator import generate_clarification_form
from app.forms.link_service import generate_shareable_link
from app.main import app
from app.models.project import ClarificationForm, ClientResponse


@pytest.fixture()
def client_and_session(tmp_path: Path):
    """Provide a FastAPI TestClient backed by an isolated temporary SQLite database."""
    db_file = tmp_path / "test_client_responses.db"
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


def _seed_shareable_form(
    db: Session,
    description: str,
    questions: list[str],
    expires_in_days: int | None = None,
) -> tuple[int, str, list[int]]:
    project = create_project(db, description, user_id=1)
    project_id = project.id
    for q_text in questions:
        q = add_custom_question(db, project_id, q_text)
        update_question_status(db, project_id, q.id, "Approved")

    form = generate_clarification_form(db, project_id)
    form, _ = generate_shareable_link(db, project_id, expires_in_days=expires_in_days)
    question_ids = [fq.id for fq in form.form_questions]
    return project_id, form.public_token or "", question_ids


def test_successful_multiple_response_submission_and_retrieval(client_and_session) -> None:
    client, session_factory = client_and_session
    with session_factory() as db:
        project_id, token, qids = _seed_shareable_form(
            db,
            "Build a booking platform.",
            [
                "Do you need user accounts?",
                "What is your target launch date?",
            ],
        )

    submit_resp = client.post(
        f"/api/v1/public/forms/{token}/submit",
        json={
            "answers": [
                {"question_id": qids[0], "answer": True},
                {"question_id": qids[1], "answer": "March 2027"},
            ]
        },
    )
    assert submit_resp.status_code == 201
    confirm = submit_resp.json()
    assert confirm["submitted_count"] == 2
    assert "submitted_at" in confirm

    # Public form retrieval must not expose private client responses
    public_get = client.get(f"/api/v1/public/forms/{token}").json()
    assert "responses" not in public_get

    # Freelancer retrieval returns persisted responses
    resp_get = client.get(f"/api/v1/projects/{project_id}/form/responses")
    assert resp_get.status_code == 200
    summary = resp_get.json()
    assert summary["project_id"] == project_id
    assert summary["total_responses"] == 2
    assert summary["responses"][0]["answer"] == "Yes"
    assert summary["responses"][1]["answer"] == "March 2027"

    # Verify persistence directly in DB
    with session_factory() as db:
        rows = list(db.scalars(select(ClientResponse)).all())
        assert len(rows) == 2


def test_required_and_empty_answer_validation(client_and_session) -> None:
    client, session_factory = client_and_session
    with session_factory() as db:
        _, token, qids = _seed_shareable_form(
            db,
            "Build a portal.",
            ["Do you need user accounts?", "What is your target launch date?"],
        )

    # Missing required answer for second question
    missing_resp = client.post(
        f"/api/v1/public/forms/{token}/submit",
        json={"answers": [{"question_id": qids[0], "answer": "Yes"}]},
    )
    assert missing_resp.status_code == 400
    assert "required" in missing_resp.json()["detail"].lower()

    # Empty/whitespace answer rejected
    empty_resp = client.post(
        f"/api/v1/public/forms/{token}/submit",
        json={
            "answers": [
                {"question_id": qids[0], "answer": "Yes"},
                {"question_id": qids[1], "answer": "   "},
            ]
        },
    )
    assert empty_resp.status_code == 400
    assert "empty" in empty_resp.json()["detail"].lower()

    # Invalid Yes/No value rejected
    bad_type = client.post(
        f"/api/v1/public/forms/{token}/submit",
        json={
            "answers": [
                {"question_id": qids[0], "answer": "Maybe"},
                {"question_id": qids[1], "answer": "Next month"},
            ]
        },
    )
    assert bad_type.status_code == 400


def test_invalid_expired_and_deactivated_token_submissions(client_and_session) -> None:
    client, session_factory = client_and_session
    with session_factory() as db:
        p_deact, tok_deact, qids_deact = _seed_shareable_form(
            db, "Project A", ["Do you need login?"]
        )
        p_exp, tok_exp, qids_exp = _seed_shareable_form(
            db, "Project B", ["Do you need login?"], expires_in_days=5
        )

    # Invalid token
    invalid = client.post(
        "/api/v1/public/forms/invalid-token-xyz/submit",
        json={"answers": [{"question_id": 1, "answer": "Yes"}]},
    )
    assert invalid.status_code == 404

    # Deactivated form
    client.patch(f"/api/v1/projects/{p_deact}/form/link/deactivate")
    deactivated = client.post(
        f"/api/v1/public/forms/{tok_deact}/submit",
        json={"answers": [{"question_id": qids_deact[0], "answer": "Yes"}]},
    )
    assert deactivated.status_code == 410

    # Expired form
    with session_factory() as db:
        form = db.scalars(
            select(ClarificationForm).where(ClarificationForm.project_id == p_exp)
        ).first()
        assert form is not None
        form.link_expires_at = datetime.now(timezone.utc) - timedelta(minutes=1)
        db.commit()

    expired = client.post(
        f"/api/v1/public/forms/{tok_exp}/submit",
        json={"answers": [{"question_id": qids_exp[0], "answer": "Yes"}]},
    )
    assert expired.status_code == 410


def test_unknown_and_cross_form_question_ids_rejected(client_and_session) -> None:
    client, session_factory = client_and_session
    with session_factory() as db:
        _, token_a, _ = _seed_shareable_form(db, "Project A", ["Question A?"])
        _, _, qids_b = _seed_shareable_form(db, "Project B", ["Question B?"])

    unknown = client.post(
        f"/api/v1/public/forms/{token_a}/submit",
        json={"answers": [{"question_id": 99999, "answer": "Answer"}]},
    )
    assert unknown.status_code == 400

    cross_form = client.post(
        f"/api/v1/public/forms/{token_a}/submit",
        json={"answers": [{"question_id": qids_b[0], "answer": "Answer"}]},
    )
    assert cross_form.status_code == 400


def test_duplicate_submission_rejected(client_and_session) -> None:
    client, session_factory = client_and_session
    with session_factory() as db:
        _, token, qids = _seed_shareable_form(db, "Project Dup", ["Do you need login?"])

    payload = {"answers": [{"question_id": qids[0], "answer": "Yes"}]}
    first = client.post(f"/api/v1/public/forms/{token}/submit", json=payload)
    assert first.status_code == 201

    second = client.post(f"/api/v1/public/forms/{token}/submit", json=payload)
    assert second.status_code == 409
    assert "already been submitted" in second.json()["detail"].lower()


def test_response_retrieval_invalid_project_isolated(client_and_session) -> None:
    client, session_factory = client_and_session
    with session_factory() as db:
        p_a, tok_a, qids_a = _seed_shareable_form(db, "Project A", ["Question A?"])
        p_b, _, _ = _seed_shareable_form(db, "Project B", ["Question B?"])

    client.post(
        f"/api/v1/public/forms/{tok_a}/submit",
        json={"answers": [{"question_id": qids_a[0], "answer": "Project A answer"}]},
    )

    resp_b = client.get(f"/api/v1/projects/{p_b}/form/responses")
    assert resp_b.status_code == 200
    assert resp_b.json()["total_responses"] == 0

    assert client.get("/api/v1/projects/99999/form/responses").status_code == 404
    assert client.get(f"/api/v1/projects/{p_a}/form/responses").json()["total_responses"] == 1
