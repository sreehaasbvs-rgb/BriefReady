from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker

from app.database.session import create_db_engine, get_db, init_db
from app.main import app
from app.models.project import (
    ClarificationQuestion,
    MissingInformation,
    Project,
    Requirement,
)
from app.services.analysis_service import run_initial_analysis


@pytest.fixture()
def client_and_session(tmp_path: Path):
    """Provide a FastAPI TestClient backed by an isolated temporary SQLite database."""
    db_file = tmp_path / "test_analysis_pipeline.db"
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


def test_complete_successful_analysis_pipeline(client_and_session) -> None:
    client, session_factory = client_and_session
    description = (
        "Build an e-commerce store.   Users must register with email. "
        "The platform must maintain 99.9% uptime. Make it modern and nice."
    )

    resp = client.post("/api/v1/projects/analyze", json={"description": description})
    assert resp.status_code == 200
    data = resp.json()

    assert data["project_id"] >= 1
    assert data["original_description"] == description
    assert "   " not in data["cleaned_description"]
    assert data["analysis_status"] == "completed"

    # Requirements, classifications, and validation results
    assert len(data["extracted_requirements"]) == 4
    categories = [c["category"] for c in data["requirement_classifications"]]
    assert categories == ["Unclear", "Functional", "Non-functional", "Unclear"]

    statuses = [v["status"] for v in data["validation_results"]]
    assert statuses == ["Needs Review", "Supported", "Supported", "Needs Review"]

    # Evidence preservation
    for req in data["extracted_requirements"]:
        assert req["source_sentence"] in data["cleaned_description"]

    # Missing information and clarification questions
    missing_cats = {m["category"] for m in data["missing_information"]}
    assert "Payment requirements" in missing_cats
    assert len(data["clarification_questions"]) > 0
    assert all(q["status"] == "Pending" for q in data["clarification_questions"])

    # Verify persistence and retrieval via GET /api/v1/projects/{project_id}
    get_resp = client.get(f"/api/v1/projects/{data['project_id']}")
    assert get_resp.status_code == 200
    saved = get_resp.json()
    assert saved["project"]["id"] == data["project_id"]
    assert len(saved["requirements"]) == 4
    assert len(saved["missing_information"]) == len(data["missing_information"])
    assert len(saved["clarification_questions"]) == len(data["clarification_questions"])

    # Also verify directly in a fresh DB session
    with session_factory() as db:
        assert db.get(Project, data["project_id"]) is not None
        assert len(list(db.scalars(select(Requirement)).all())) == 4


def test_empty_and_invalid_input_rejected(client_and_session) -> None:
    client, session_factory = client_and_session

    assert client.post("/api/v1/projects/analyze", json={"description": ""}).status_code == 422
    assert client.post("/api/v1/projects/analyze", json={"description": "   \n\t  "}).status_code == 422
    assert client.post("/api/v1/projects/analyze", json={}).status_code == 422
    assert (
        client.post(
            "/api/v1/projects/analyze", json={"description": "a" * 10001}
        ).status_code
        == 422
    )

    with session_factory() as db:
        with pytest.raises(ValueError):
            run_initial_analysis(db, "   ")


def test_database_rollback_on_pipeline_failure(client_and_session, monkeypatch) -> None:
    client, session_factory = client_and_session

    def _fail_commit(_self) -> None:
        raise SQLAlchemyError("Simulated commit failure")

    monkeypatch.setattr(Session, "commit", _fail_commit)

    resp = client.post(
        "/api/v1/projects/analyze",
        json={"description": "Build an e-commerce store. Users must log in."},
    )
    assert resp.status_code == 500

    # Verify nothing was persisted due to rollback
    with session_factory() as db:
        assert list(db.scalars(select(Project)).all()) == []
        assert list(db.scalars(select(Requirement)).all()) == []
        assert list(db.scalars(select(MissingInformation)).all()) == []
        assert list(db.scalars(select(ClarificationQuestion)).all()) == []


def test_retrieve_nonexistent_project_returns_404(client_and_session) -> None:
    client, _ = client_and_session
    assert client.get("/api/v1/projects/99999").status_code == 404
