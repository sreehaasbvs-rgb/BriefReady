from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker

from app.database.session import create_db_engine, get_db, init_db
from app.main import app
from app.models.project import ReanalysisResult


@pytest.fixture()
def client_and_session(tmp_path: Path):
    """Provide a FastAPI TestClient backed by an isolated temporary SQLite database."""
    db_file = tmp_path / "test_reanalysis.db"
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


def _setup_project_until_submission(
    client: TestClient,
    description: str,
    approve_indices: list[int] | None = None,
    answers_override: dict[int, str | bool] | None = None,
) -> tuple[int, str, list[dict]]:
    analyze_resp = client.post("/api/v1/projects/analyze", json={"description": description})
    assert analyze_resp.status_code == 200
    project_id = analyze_resp.json()["project_id"]

    questions = client.get(f"/api/v1/projects/{project_id}/questions").json()
    indices = approve_indices if approve_indices is not None else list(range(len(questions)))
    for idx in indices:
        q_id = questions[idx]["id"]
        client.patch(
            f"/api/v1/projects/{project_id}/questions/{q_id}/status",
            json={"status": "Approved"},
        )

    form_resp = client.post(f"/api/v1/projects/{project_id}/form")
    assert form_resp.status_code == 201
    link_resp = client.post(f"/api/v1/projects/{project_id}/form/link")
    token = link_resp.json()["public_token"]

    public_form = client.get(f"/api/v1/public/forms/{token}").json()
    form_questions = public_form["questions"]

    if answers_override is not None:
        answers_payload = []
        for i, fq in enumerate(form_questions):
            val = answers_override.get(i, "Confirmed details provided.")
            if fq["field_type"] == "Multiple choice" and fq.get("options"):
                if isinstance(val, list):
                    answers_payload.append({"question_id": fq["question_id"], "answer": val})
                elif val in fq["options"]:
                    answers_payload.append({"question_id": fq["question_id"], "answer": [val]})
                elif val == "Not sure":
                    answers_payload.append({"question_id": fq["question_id"], "answer": ["Not sure yet"]})
                else:
                    answers_payload.append(
                        {"question_id": fq["question_id"], "answer": ["Other"], "other_text": str(val)}
                    )
            elif fq["field_type"] == "Single choice" and fq.get("options"):
                if val in fq["options"]:
                    answers_payload.append({"question_id": fq["question_id"], "answer": val})
                elif val == "Not sure":
                    answers_payload.append({"question_id": fq["question_id"], "answer": "Not sure yet"})
                else:
                    answers_payload.append(
                        {"question_id": fq["question_id"], "answer": "Other", "other_text": str(val)}
                    )
            else:
                answers_payload.append({"question_id": fq["question_id"], "answer": val})

        submit_resp = client.post(
            f"/api/v1/public/forms/{token}/submit",
            json={"answers": answers_payload},
        )
        assert submit_resp.status_code == 201

    return project_id, token, form_questions


def test_successful_reanalysis_and_newly_confirmed_requirements(client_and_session) -> None:
    client, _ = client_and_session
    description = "Build an e-commerce store. Make it modern and nice."
    project_id, token, form_questions = _setup_project_until_submission(
        client,
        description,
        approve_indices=[0, 1],
        answers_override={
            0: "Use a clean minimalist layout with dark mode.",
            1: "Stripe with USD and EUR credit card payments.",
        },
    )

    reanalyze_resp = client.post(f"/api/v1/projects/{project_id}/reanalyze")
    assert reanalyze_resp.status_code == 200
    data = reanalyze_resp.json()

    assert data["project_id"] == project_id
    assert data["reanalysis_status"] == "completed"
    assert len(data["client_response_references"]) == len(form_questions)

    # Newly confirmed requirements from client answers
    assert len(data["newly_confirmed_requirements"]) >= 2
    assert all(
        item["is_client_confirmed"] is True
        for item in data["newly_confirmed_requirements"]
    )

    # Original evidence preserved on updated requirements
    for req in data["updated_requirements"]:
        assert req["supporting_evidence"]

    # Initial requirement linked to Q0 was clarified -> Confirmed
    assert any(req["validation_status"] == "Confirmed" for req in data["updated_requirements"])

    # AI recommendations strictly separated from client-confirmed requirements
    assert len(data["ai_recommendations"]) >= 1
    assert all(
        rec["is_client_confirmed"] is False and rec["type"] == "ai_recommendation"
        for rec in data["ai_recommendations"]
    )


def test_resolution_of_missing_information(client_and_session) -> None:
    client, _ = client_and_session
    description = "Build an e-commerce store to sell handmade jewelry."
    analyze = client.post("/api/v1/projects/analyze", json={"description": description}).json()
    project_id = analyze["project_id"]

    questions = client.get(f"/api/v1/projects/{project_id}/questions").json()
    payment_q = next(
        q
        for q in questions
        if "payment" in q["question_text"].lower() or "pay for" in q["question_text"].lower()
    )
    client.patch(
        f"/api/v1/projects/{project_id}/questions/{payment_q['id']}/status",
        json={"status": "Approved"},
    )

    client.post(f"/api/v1/projects/{project_id}/form")
    token = client.post(f"/api/v1/projects/{project_id}/form/link").json()["public_token"]
    fqs = client.get(f"/api/v1/public/forms/{token}").json()["questions"]

    client.post(
        f"/api/v1/public/forms/{token}/submit",
        json={
            "answers": [
                {
                    "question_id": fqs[0]["question_id"],
                    "answer": "Stripe and PayPal supporting USD credit card payments.",
                }
            ]
        },
    )

    reanalysis = client.post(f"/api/v1/projects/{project_id}/reanalyze").json()
    resolved_cats = {m["category"] for m in reanalysis["resolved_missing_information"]}
    remaining_cats = {m["category"] for m in reanalysis["remaining_missing_information"]}

    assert "Payment requirements" in resolved_cats
    assert "Payment requirements" not in remaining_cats


def test_unresolved_or_unclear_client_answers_generate_followup(client_and_session) -> None:
    client, _ = client_and_session
    description = "Make it modern and nice."
    project_id, _, _ = _setup_project_until_submission(
        client,
        description,
        approve_indices=[0],
        answers_override={0: "Not sure"},
    )

    reanalysis = client.post(f"/api/v1/projects/{project_id}/reanalyze").json()
    assert len(reanalysis["newly_confirmed_requirements"]) == 0
    assert len(reanalysis["updated_clarification_questions"]) >= 1
    assert any(
        req["validation_status"] == "Needs Review"
        for req in reanalysis["updated_requirements"]
    )


def test_invalid_project_and_no_responses_errors(client_and_session) -> None:
    client, _ = client_and_session

    assert client.post("/api/v1/projects/99999/reanalyze").status_code == 404
    assert client.get("/api/v1/projects/99999/reanalysis").status_code == 404

    project_id, _, _ = _setup_project_until_submission(
        client,
        "Build a booking portal.",
        approve_indices=[0],
        answers_override=None,  # No responses submitted
    )
    no_resp = client.post(f"/api/v1/projects/{project_id}/reanalyze")
    assert no_resp.status_code == 400
    assert "no submitted client responses" in no_resp.json()["detail"].lower()


def test_reanalysis_persistence_and_rollback_on_error(
    client_and_session, monkeypatch
) -> None:
    client, session_factory = client_and_session
    project_id, _, _ = _setup_project_until_submission(
        client,
        "Users must log in. Make it modern and nice.",
        approve_indices=[0],
        answers_override={0: "Use a clean dashboard with blue theme."},
    )

    # First verify successful persistence and GET retrieval
    post_resp = client.post(f"/api/v1/projects/{project_id}/reanalyze")
    assert post_resp.status_code == 200
    get_resp = client.get(f"/api/v1/projects/{project_id}/reanalysis")
    assert get_resp.status_code == 200
    assert get_resp.json()["reanalysis_id"] == post_resp.json()["reanalysis_id"]

    # Historical original description and initial requirements must remain intact
    hist_resp = client.get(f"/api/v1/projects/{project_id}").json()
    assert hist_resp["project"]["original_description"] == "Users must log in. Make it modern and nice."
    assert len(hist_resp["requirements"]) == 2

    # Simulate DB commit failure during a second reanalysis
    def _fail_commit(_self) -> None:
        raise SQLAlchemyError("Simulated reanalysis commit error")

    monkeypatch.setattr(Session, "commit", _fail_commit)
    err_resp = client.post(f"/api/v1/projects/{project_id}/reanalyze")
    assert err_resp.status_code == 500

    with session_factory() as db:
        rows = list(db.scalars(select(ReanalysisResult)).all())
        assert len(rows) == 1
