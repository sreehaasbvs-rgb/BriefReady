from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker

from app.database.repository import create_project
from app.database.session import create_db_engine, get_db, init_db
from app.main import app
from app.models.project import ExecutionReport


@pytest.fixture()
def client_and_session(tmp_path: Path):
    """Provide a FastAPI TestClient backed by an isolated temporary SQLite database."""
    db_file = tmp_path / "test_execution_report.db"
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


def _seed_full_reanalyzed_project(client: TestClient) -> int:
    description = (
        "Build an e-commerce store. Users must register with email. "
        "The platform must maintain 99.9% uptime. Make it modern and nice."
    )
    project_id = client.post(
        "/api/v1/projects/analyze", json={"description": description}
    ).json()["project_id"]

    questions = client.get(f"/api/v1/projects/{project_id}/questions").json()
    for q in questions[:2]:
        client.patch(
            f"/api/v1/projects/{project_id}/questions/{q['id']}/status",
            json={"status": "Approved"},
        )

    client.post(f"/api/v1/projects/{project_id}/form")
    token = client.post(f"/api/v1/projects/{project_id}/form/link").json()["public_token"]
    fqs = client.get(f"/api/v1/public/forms/{token}").json()["questions"]

    answers = []
    for fq in fqs:
        if fq["field_type"] == "Multiple choice" and fq.get("options"):
            answers.append({"question_id": fq["question_id"], "answer": [fq["options"][0]]})
        elif fq["field_type"] == "Single choice" and fq.get("options"):
            answers.append({"question_id": fq["question_id"], "answer": fq["options"][0]})
        elif fq["field_type"] == "Yes/No":
            answers.append({"question_id": fq["question_id"], "answer": True})
        else:
            answers.append(
                {
                    "question_id": fq["question_id"],
                    "answer": "Minimalist UI with dark mode and Stripe USD payments.",
                }
            )

    client.post(f"/api/v1/public/forms/{token}/submit", json={"answers": answers})
    client.post(f"/api/v1/projects/{project_id}/reanalyze")
    return project_id


def test_successful_report_generation_sections_and_retrieval(client_and_session) -> None:
    client, session_factory = client_and_session
    project_id = _seed_full_reanalyzed_project(client)

    create_resp = client.post(
        f"/api/v1/projects/{project_id}/report",
        json={"project_name": "Artisan Jewelry Store"},
    )
    assert create_resp.status_code == 201
    data = create_resp.json()

    assert data["project_id"] == project_id
    assert data["report_status"] == "generated"
    assert data["version"] == 1

    report = data["report"]
    expected_sections = {
        "project_overview",
        "features_to_implement",
        "functional_requirements",
        "ui_and_design_requirements",
        "technical_requirements",
        "deliverables",
        "development_tasks",
        "dependencies_and_constraints",
        "unresolved_decisions",
        "ai_recommendations",
        "implementation_checklist",
    }
    assert set(report.keys()) == expected_sections

    # Overview & functional requirements with evidence traceability
    assert report["project_overview"]["project_name"] == "Artisan Jewelry Store"
    assert len(report["functional_requirements"]) >= 1
    assert all(r["evidence"] for r in report["functional_requirements"])

    # Only client-evidenced technologies listed
    techs = [
        t["technology"]
        for t in report["technical_requirements"]["technologies"]
    ]
    assert "Kubernetes" not in techs

    # AI recommendations strictly separated from confirmed requirements
    assert len(report["ai_recommendations"]) >= 1
    assert all(
        rec["is_client_confirmed"] is False and rec["label"] == "AI Recommendation"
        for rec in report["ai_recommendations"]
    )

    # Retrieve persisted report via GET
    get_resp = client.get(f"/api/v1/projects/{project_id}/report")
    assert get_resp.status_code == 200
    assert get_resp.json()["report_id"] == data["report_id"]

    with session_factory() as db:
        assert db.scalars(select(ExecutionReport)).first() is not None


def test_report_generation_without_client_responses_preserves_unresolved(
    client_and_session,
) -> None:
    client, _ = client_and_session
    project_id = client.post(
        "/api/v1/projects/analyze",
        json={"description": "Users must log in. Make it modern."},
    ).json()["project_id"]

    resp = client.post(f"/api/v1/projects/{project_id}/report")
    assert resp.status_code == 201
    report = resp.json()["report"]
    assert len(report["unresolved_decisions"]["unanswered_questions"]) >= 1


def test_duplicate_report_and_regeneration(client_and_session) -> None:
    client, _ = client_and_session
    project_id = _seed_full_reanalyzed_project(client)

    first = client.post(f"/api/v1/projects/{project_id}/report")
    assert first.status_code == 201

    duplicate = client.post(f"/api/v1/projects/{project_id}/report")
    assert duplicate.status_code == 409

    regen = client.post(
        f"/api/v1/projects/{project_id}/report",
        json={"project_name": "Updated Name", "regenerate": True},
    )
    assert regen.status_code == 201
    assert regen.json()["version"] == 2
    assert regen.json()["report_status"] == "updated"
    assert regen.json()["report"]["project_overview"]["project_name"] == "Updated Name"


def test_invalid_project_missing_analysis_and_db_error(
    client_and_session, monkeypatch
) -> None:
    client, session_factory = client_and_session

    assert client.post("/api/v1/projects/99999/report").status_code == 404
    assert client.get("/api/v1/projects/99999/report").status_code == 404

    with session_factory() as db:
        empty_project = create_project(db, "Raw unanalyzed project.", user_id=1)
        empty_id = empty_project.id

    missing_analysis = client.post(f"/api/v1/projects/{empty_id}/report")
    assert missing_analysis.status_code == 400
    assert "no analysis data" in missing_analysis.json()["detail"].lower()

    project_id = _seed_full_reanalyzed_project(client)

    def _fail_commit(_self) -> None:
        raise SQLAlchemyError("Simulated report commit failure")

    monkeypatch.setattr(Session, "commit", _fail_commit)
    err = client.post(f"/api/v1/projects/{project_id}/report")
    assert err.status_code == 500

    with session_factory() as db:
        assert db.scalars(select(ExecutionReport)).first() is None


def test_client_questions_never_become_development_tasks(client_and_session) -> None:
    client, _ = client_and_session
    project_id = _seed_full_reanalyzed_project(client)

    resp = client.post(f"/api/v1/projects/{project_id}/report")
    assert resp.status_code == 201
    report = resp.json()["report"]

    for task in report["development_tasks"]:
        assert "?" not in task["title"], f"Question leaked into task: {task['title']}"
        assert "->" not in task["title"], f"Raw Q->A leaked into task: {task['title']}"
        assert task.get("priority") in {"High", "Medium", "Normal"}
        assert task.get("description")



def test_report_separates_integrations_from_technologies_and_keeps_overview_concise(
    client_and_session,
) -> None:
    client, _ = client_and_session
    brief = (
        "Build a healthcare clinic portal using Python and PostgreSQL. "
        "Patients must register with email and receive WhatsApp reminders. "
        "Support UPI payments and maintain 99.9% uptime with HTTPS encryption."
    )
    project_id = client.post(
        "/api/v1/projects/analyze",
        json={"project_name": "Clinic Portal", "description": brief},
    ).json()["project_id"]

    resp = client.post(
        f"/api/v1/projects/{project_id}/report",
        json={"project_name": "Clinic Portal"},
    )
    assert resp.status_code == 201
    report = resp.json()["report"]

    # Overview should be concise rather than dumping the entire brief
    assert report["project_overview"]["summary"] != brief

    # Programming technologies must NOT include UPI or WhatsApp
    tech_names = {t["technology"] for t in report["technical_requirements"]["technologies"]}
    assert "Python" in tech_names
    assert "PostgreSQL" in tech_names
    assert "UPI" not in tech_names
    assert "WhatsApp" not in tech_names

    # Payment methods and channels must be represented in integrations_and_data
    integ_stmts = " ".join(
        i["statement"] for i in report["technical_requirements"]["integrations_and_data"]
    )
    assert "UPI" in integ_stmts
    assert "WhatsApp" in integ_stmts

    # Security and Performance/Reliability are separated
    assert len(report["technical_requirements"]["security_requirements"]) >= 1
    assert len(report["technical_requirements"]["performance_and_reliability"]) >= 1
