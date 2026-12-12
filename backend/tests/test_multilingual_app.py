from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app.database.session import create_db_engine, get_db, init_db
from app.main import app


@pytest.fixture()
def client(tmp_path: Path):
    """Provide a FastAPI TestClient backed by an isolated temporary SQLite database."""
    db_file = tmp_path / "test_multilingual_app.db"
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


def test_user_language_preference_persistence_and_switching(client: TestClient) -> None:
    signup_resp = client.post(
        "/api/v1/auth/signup",
        json={
            "full_name": "Priya Sharma",
            "email": "priya@example.com",
            "password": "password123",
            "preferred_language": "hi",
        },
    )
    assert signup_resp.status_code == 201
    data = signup_resp.json()
    assert data["user"]["preferred_language"] == "hi"
    headers = {"Authorization": f"Bearer {data['access_token']}"}

    # Verify /auth/me returns saved preference
    me_resp = client.get("/api/v1/auth/me", headers=headers)
    assert me_resp.status_code == 200
    assert me_resp.json()["preferred_language"] == "hi"

    # Switch language from Settings (/auth/me PATCH) to Urdu (RTL)
    patch_resp = client.patch(
        "/api/v1/auth/me",
        json={"preferred_language": "ur"},
        headers=headers,
    )
    assert patch_resp.status_code == 200
    assert patch_resp.json()["preferred_language"] == "ur"

    # Logout and log back in -> language preference persists
    client.post("/api/v1/auth/logout", headers=headers)
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": "priya@example.com", "password": "password123"},
    )
    assert login_resp.status_code == 200
    assert login_resp.json()["user"]["preferred_language"] == "ur"


def test_localized_analysis_questions_report_and_regional_shared_form_response(
    client: TestClient,
) -> None:
    signup_resp = client.post(
        "/api/v1/auth/signup",
        json={
            "full_name": "Kiran Rao",
            "email": "kiran@example.com",
            "password": "password123",
            "preferred_language": "hi",
        },
    )
    headers = {"Authorization": f"Bearer {signup_resp.json()['access_token']}"}

    # Analyze an English/mixed brief as a Hindi-preferring user
    analyze_resp = client.post(
        "/api/v1/projects/analyze",
        json={
            "project_name": "Bakery App",
            "description": "Build an e-commerce store to sell cakes online. Make it modern and nice.",
        },
        headers=headers,
    )
    assert analyze_resp.status_code == 200
    analysis = analyze_resp.json()
    project_id = analysis["project_id"]

    # At least one generated clarification question should be localized into Hindi
    q_texts = [q["question_text"] for q in analysis["clarification_questions"]]
    assert any(any("\u0900" <= ch <= "\u097F" for ch in q) for q in q_texts)

    # Approve first question, generate form, submit a Hinglish client answer
    qid = analysis["clarification_questions"][0]["id"]
    client.patch(
        f"/api/v1/projects/{project_id}/questions/{qid}/status",
        json={"status": "Approved"},
        headers=headers,
    )
    client.post(f"/api/v1/projects/{project_id}/form", headers=headers)
    token = client.post(f"/api/v1/projects/{project_id}/form/link", headers=headers).json()[
        "public_token"
    ]
    fqs = client.get(f"/api/v1/public/forms/{token}").json()["questions"]

    raw_regional_answer = "Website mein admin dashboard chahiye."
    submit_resp = client.post(
        f"/api/v1/public/forms/{token}/submit",
        json={"answers": [{"question_id": fqs[0]["question_id"], "answer": raw_regional_answer}]},
    )
    assert submit_resp.status_code == 201

    # Original regional response is preserved verbatim
    responses = client.get(
        f"/api/v1/projects/{project_id}/form/responses", headers=headers
    ).json()["responses"]
    assert raw_regional_answer in responses[0]["answer"]

    # Reanalyze + generate localized Execution Report
    re_resp = client.post(f"/api/v1/projects/{project_id}/reanalyze", headers=headers)
    assert re_resp.status_code == 200

    rep_resp = client.post(
        f"/api/v1/projects/{project_id}/report",
        json={"project_name": "Bakery App"},
        headers=headers,
    )
    assert rep_resp.status_code == 201
    report = rep_resp.json()["report"]
    roadmap_titles = " ".join(t["title"] for t in report["development_tasks"])
    assert any("\u0900" <= ch <= "\u097F" for ch in roadmap_titles)


@pytest.mark.parametrize(
    ("lang", "unicode_range"),
    [
        ("hi", ("\u0900", "\u097F")),
        ("te", ("\u0c00", "\u0c7f")),
        ("ta", ("\u0b80", "\u0bff")),
        ("ur", ("\u0600", "\u06ff")),
    ],
)
def test_localized_questions_and_reports_across_languages(
    client: TestClient,
    lang: str,
    unicode_range: tuple[str, str],
) -> None:
    signup_resp = client.post(
        "/api/v1/auth/signup",
        json={
            "full_name": f"User {lang}",
            "email": f"user_{lang}@example.com",
            "password": "password123",
            "preferred_language": lang,
        },
    )
    assert signup_resp.status_code == 201
    headers = {"Authorization": f"Bearer {signup_resp.json()['access_token']}"}

    raw_brief = "Website lo login feature undali. Build an online store to sell handmade gifts."
    analyze_resp = client.post(
        "/api/v1/projects/analyze",
        json={"project_name": f"Store {lang}", "description": raw_brief},
        headers=headers,
    )
    assert analyze_resp.status_code == 200
    analysis = analyze_resp.json()
    project_id = analysis["project_id"]

    lo, hi = unicode_range
    q_texts = " ".join(q["question_text"] for q in analysis["clarification_questions"])
    assert any(lo <= ch <= hi for ch in q_texts)

    # Original client evidence must remain verbatim in English/Tenglish regardless of UI language
    evidences = " ".join(
        r.get("source_sentence", "") for r in analysis["validation_results"]
    )
    assert "Website lo login feature undali" in evidences

    rep_resp = client.post(
        f"/api/v1/projects/{project_id}/report",
        json={"project_name": f"Store {lang}"},
        headers=headers,
    )
    assert rep_resp.status_code == 201
    report = rep_resp.json()["report"]
    roadmap_and_deliverables = " ".join(
        [t["title"] for t in report["development_tasks"]]
        + [d["deliverable"] for d in report["deliverables"]]
    )
    assert any(lo <= ch <= hi for ch in roadmap_and_deliverables)
