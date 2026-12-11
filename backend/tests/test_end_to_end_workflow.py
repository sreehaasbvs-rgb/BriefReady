from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app.database.session import create_db_engine, get_db, init_db
from app.main import app


@pytest.fixture()
def e2e_client(tmp_path: Path):
    """Provide a FastAPI TestClient backed by an isolated temporary SQLite database."""
    db_file = tmp_path / "test_e2e.db"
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
                "full_name": "E2E Freelancer",
                "email": "e2e@example.com",
                "password": "password123",
            },
        )
        client.headers.update({"Authorization": f"Bearer {signup.json()['access_token']}"})
        yield client

    app.dependency_overrides.clear()
    test_engine.dispose()


def test_complete_15_step_backend_workflow(e2e_client: TestClient) -> None:
    # 0. Root health check & CORS preflight for React frontend
    root_resp = e2e_client.get("/")
    assert root_resp.status_code == 200
    assert root_resp.json() == {"message": "BriefReady API is running"}

    cors_resp = e2e_client.options(
        "/api/v1/projects/analyze",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "POST",
        },
    )
    assert cors_resp.status_code == 200
    assert cors_resp.headers.get("access-control-allow-origin") == "http://localhost:5173"

    # 1-5. Freelancer submits informal description -> preprocess, extract, classify, validate, missing info, questions
    description = (
        "Build an e-commerce store.   Users must register with email. "
        "The platform must maintain 99.9% uptime. Make it modern and nice."
    )
    analyze_resp = e2e_client.post(
        "/api/v1/projects/analyze", json={"description": description}
    )
    assert analyze_resp.status_code == 200
    analysis = analyze_resp.json()
    project_id = analysis["project_id"]
    assert analysis["analysis_status"] == "completed"
    assert len(analysis["extracted_requirements"]) == 4
    assert len(analysis["missing_information"]) > 0
    assert len(analysis["clarification_questions"]) > 0

    # 6. Freelancer reviews, edits, adds custom, rejects one, and approves questions
    questions = e2e_client.get(f"/api/v1/projects/{project_id}/questions").json()
    q_first = questions[0]
    q_second = questions[1]
    q_last = questions[-1]

    e2e_client.patch(
        f"/api/v1/projects/{project_id}/questions/{q_first['id']}",
        json={"question_text": "What visual style and layout do you prefer?"},
    )
    e2e_client.patch(
        f"/api/v1/projects/{project_id}/questions/{q_first['id']}/status",
        json={"status": "Approved"},
    )
    e2e_client.patch(
        f"/api/v1/projects/{project_id}/questions/{q_second['id']}/status",
        json={"status": "Approved"},
    )
    e2e_client.patch(
        f"/api/v1/projects/{project_id}/questions/{q_last['id']}/status",
        json={"status": "Rejected"},
    )

    approved = e2e_client.get(
        f"/api/v1/projects/{project_id}/questions/approved"
    ).json()
    assert len(approved) == 2

    # 7. Generate client clarification form
    form_resp = e2e_client.post(f"/api/v1/projects/{project_id}/form")
    assert form_resp.status_code == 201
    assert len(form_resp.json()["questions"]) == 2

    # 8. Generate unique shareable link
    link_resp = e2e_client.post(f"/api/v1/projects/{project_id}/form/link")
    assert link_resp.status_code == 200
    token = link_resp.json()["public_token"]

    # 9. Client accesses form without authentication
    public_form = e2e_client.get(f"/api/v1/public/forms/{token}")
    assert public_form.status_code == 200
    public_questions = public_form.json()["questions"]
    assert len(public_questions) == 2

    # 10. Client submits answers
    answers_payload = []
    for i, fq in enumerate(public_questions):
        if fq["field_type"] == "Multiple choice" and fq.get("options"):
            answers_payload.append(
                {
                    "question_id": fq["question_id"],
                    "answer": ["UPI", "Other"],
                    "other_text": "Stripe USD credit card",
                }
            )
        elif fq["field_type"] == "Single choice" and fq.get("options"):
            answers_payload.append(
                {
                    "question_id": fq["question_id"],
                    "answer": fq["options"][0],
                }
            )
        elif fq["field_type"] == "Yes/No":
            answers_payload.append({"question_id": fq["question_id"], "answer": True})
        else:
            answers_payload.append(
                {
                    "question_id": fq["question_id"],
                    "answer": "Clean minimalist layout with dark mode.",
                }
            )

    submit_resp = e2e_client.post(
        f"/api/v1/public/forms/{token}/submit",
        json={"answers": answers_payload},
    )
    assert submit_resp.status_code == 201
    assert submit_resp.json()["submitted_count"] == 2

    # 11. Freelancer retrieves client responses
    responses_resp = e2e_client.get(f"/api/v1/projects/{project_id}/form/responses")
    assert responses_resp.status_code == 200
    assert responses_resp.json()["total_responses"] == 2

    # 12-13. Post-clarification reanalysis runs and preserves historical data
    reanalysis_resp = e2e_client.post(f"/api/v1/projects/{project_id}/reanalyze")
    assert reanalysis_resp.status_code == 200
    reanalysis = reanalysis_resp.json()
    assert reanalysis["reanalysis_status"] == "completed"
    assert len(reanalysis["newly_confirmed_requirements"]) == 2
    assert all(
        rec["is_client_confirmed"] is False
        for rec in reanalysis["ai_recommendations"]
    )

    # Historical original description & initial requirements preserved
    hist = e2e_client.get(f"/api/v1/projects/{project_id}").json()
    assert hist["project"]["original_description"] == description
    assert len(hist["requirements"]) == 4

    # 14-15. Final project execution report generated and retrieved
    report_resp = e2e_client.post(
        f"/api/v1/projects/{project_id}/report",
        json={"project_name": "Artisan Jewelry Store"},
    )
    assert report_resp.status_code == 201
    report_data = report_resp.json()
    assert report_data["project_id"] == project_id
    assert report_data["report"]["project_overview"]["project_name"] == "Artisan Jewelry Store"

    fetched_report = e2e_client.get(f"/api/v1/projects/{project_id}/report")
    assert fetched_report.status_code == 200
    assert fetched_report.json()["report_id"] == report_data["report_id"]
