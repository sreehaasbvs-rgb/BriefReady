from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import sessionmaker

from app.database.session import create_db_engine, get_db, init_db
from app.main import app
from app.models.project import UserSession


@pytest.fixture()
def e2e_client(tmp_path: Path):
    """Isolated FastAPI TestClient backed by a temporary SQLite database."""
    db_file = tmp_path / "e2e_briefready.db"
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
        yield client, session_factory

    app.dependency_overrides.clear()
    test_engine.dispose()


def _signup(client: TestClient, name: str, email: str, password: str = "securepass123") -> dict:
    resp = client.post(
        "/api/v1/auth/signup",
        json={"full_name": name, "email": email, "password": password},
    )
    assert resp.status_code == 201
    return resp.json()


def test_complete_14_step_workflow_and_multi_user_isolation(e2e_client) -> None:
    client, _ = e2e_client

    # 1. User registration (two separate accounts)
    alice = _signup(client, "Alice Designer", "alice.e2e@example.com")
    bob = _signup(client, "Bob Developer", "bob.e2e@example.com")
    alice_headers = {"Authorization": f"Bearer {alice['access_token']}"}
    bob_headers = {"Authorization": f"Bearer {bob['access_token']}"}

    # 2. Logout & Login
    assert client.post("/api/v1/auth/logout", headers=alice_headers).status_code == 200
    assert client.get("/api/v1/auth/me", headers=alice_headers).status_code == 401

    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": "alice.e2e@example.com", "password": "securepass123", "remember_me": True},
    )
    assert login_resp.status_code == 200
    remembered_exp = datetime.fromisoformat(login_resp.json()["expires_at"])

    short_login = client.post(
        "/api/v1/auth/login",
        json={"email": "alice.e2e@example.com", "password": "securepass123", "remember_me": False},
    )
    assert short_login.status_code == 200
    short_exp = datetime.fromisoformat(short_login.json()["expires_at"])
    assert (remembered_exp - short_exp) >= timedelta(days=28)

    alice_headers = {"Authorization": f"Bearer {login_resp.json()['access_token']}"}

    # 3. User-specific project dashboard starts empty
    assert client.get("/api/v1/projects", headers=alice_headers).json() == []

    # 4 & 5. Project creation + Initial AI analysis for both users
    alice_analyze = client.post(
        "/api/v1/projects/analyze",
        json={
            "project_name": "Studio Booking Portal",
            "description": (
                "Clients can browse yoga classes and book a session online. "
                "Instructors manage schedules and maybe send reminders."
            ),
        },
        headers=alice_headers,
    )
    assert alice_analyze.status_code == 200
    a_pid = alice_analyze.json()["project_id"]

    bob_analyze = client.post(
        "/api/v1/projects/analyze",
        json={
            "project_name": "Bob Store",
            "description": "Customers browse products and pay online.",
        },
        headers=bob_headers,
    )
    assert bob_analyze.status_code == 200
    b_pid = bob_analyze.json()["project_id"]

    # Verify isolation on dashboard & direct endpoints
    assert [p["id"] for p in client.get("/api/v1/projects", headers=alice_headers).json()] == [a_pid]
    assert [p["id"] for p in client.get("/api/v1/projects", headers=bob_headers).json()] == [b_pid]
    assert client.get(f"/api/v1/projects/{a_pid}", headers=bob_headers).status_code == 403
    assert client.get(f"/api/v1/projects/{a_pid}/questions", headers=bob_headers).status_code == 403
    assert client.delete(f"/api/v1/projects/{a_pid}", headers=bob_headers).status_code == 403

    # 6 & 7. Requirement extraction & clarification question generation
    detail = client.get(f"/api/v1/projects/{a_pid}", headers=alice_headers).json()
    assert len(detail["requirements"]) >= 2

    questions = client.get(f"/api/v1/projects/{a_pid}/questions", headers=alice_headers).json()
    assert len(questions) >= 1

    # 8. Freelancer question editing & approval
    first_q = questions[0]
    edited = client.patch(
        f"/api/v1/projects/{a_pid}/questions/{first_q['id']}",
        json={"question_text": f"{first_q['question_text']} (Please specify)"},
        headers=alice_headers,
    )
    assert edited.status_code == 200

    for q in questions:
        st = client.patch(
            f"/api/v1/projects/{a_pid}/questions/{q['id']}/status",
            json={"status": "Approved"},
            headers=alice_headers,
        )
        assert st.status_code == 200

    # 9. Client form generation
    form_resp = client.post(f"/api/v1/projects/{a_pid}/form", headers=alice_headers)
    assert form_resp.status_code == 201
    form_data = form_resp.json()
    assert len(form_data["questions"]) == len(questions)

    # 10. Public shareable link access (unauthenticated)
    link_resp = client.post(f"/api/v1/projects/{a_pid}/form/link", headers=alice_headers)
    assert link_resp.status_code == 200
    token = link_resp.json()["public_token"]

    public_form = client.get(f"/api/v1/public/forms/{token}")
    assert public_form.status_code == 200
    assert len(public_form.json()["questions"]) == len(questions)

    # 11. Client response submission
    def _build_valid_answer(fq: dict, text: str) -> dict:
        qid = fq["question_id"]
        ftype = fq.get("field_type", "Short text")
        opts = fq.get("options") or []
        if ftype == "Yes/No":
            return {"question_id": qid, "answer": "Yes", "additional_details": text}
        if ftype == "Single choice" and opts:
            if text in opts:
                return {"question_id": qid, "answer": text}
            if "Other" in opts:
                return {"question_id": qid, "answer": "Other", "other_text": text}
            return {"question_id": qid, "answer": opts[0], "additional_details": text}
        if ftype == "Multiple choice" and opts:
            if text in opts:
                return {"question_id": qid, "answer": [text]}
            if "Other" in opts:
                return {"question_id": qid, "answer": ["Other"], "other_text": text}
            return {"question_id": qid, "answer": [opts[0]], "additional_details": text}
        return {"question_id": qid, "answer": text}

    answers = [
        _build_valid_answer(fq, "Email reminders 24 hours before class.")
        for fq in public_form.json()["questions"]
    ]
    sub_resp = client.post(
        f"/api/v1/public/forms/{token}/submit",
        json={"answers": answers},
    )
    assert sub_resp.status_code == 201

    responses_view = client.get(
        f"/api/v1/projects/{a_pid}/form/responses", headers=alice_headers
    )
    assert responses_view.status_code == 200
    assert responses_view.json()["total_responses"] == len(answers)

    # 12. Post-clarification reanalysis
    reanalysis_resp = client.post(
        f"/api/v1/projects/{a_pid}/reanalyze", headers=alice_headers
    )
    assert reanalysis_resp.status_code == 200
    assert reanalysis_resp.json()["reanalysis_status"] == "completed"

    # 13. Final execution report generation
    report_resp = client.post(
        f"/api/v1/projects/{a_pid}/report",
        json={"project_name": "Studio Booking Portal", "regenerate": False},
        headers=alice_headers,
    )
    assert report_resp.status_code == 201
    assert report_resp.json()["report"]["project_overview"]["project_name"] == "Studio Booking Portal"

    # 14. Persistence after logout & re-login
    client.post("/api/v1/auth/logout", headers=alice_headers)
    relogin = client.post(
        "/api/v1/auth/login",
        json={"email": "alice.e2e@example.com", "password": "securepass123"},
    )
    assert relogin.status_code == 200
    new_headers = {"Authorization": f"Bearer {relogin.json()['access_token']}"}

    proj_list = client.get("/api/v1/projects", headers=new_headers).json()
    assert len(proj_list) == 1
    assert proj_list[0]["status"] == "Execution report generated"
    assert client.get(f"/api/v1/projects/{a_pid}/report", headers=new_headers).status_code == 200


def test_error_scenarios_and_incomplete_workflows(e2e_client) -> None:
    client, session_factory = e2e_client

    user = _signup(client, "Error Tester", "errors@example.com")
    headers = {"Authorization": f"Bearer {user['access_token']}"}

    # Duplicate signup email -> 409
    dup_signup = client.post(
        "/api/v1/auth/signup",
        json={"full_name": "Dup", "email": "errors@example.com", "password": "securepass123"},
    )
    assert dup_signup.status_code == 409

    # Invalid inputs on signup / login
    assert (
        client.post(
            "/api/v1/auth/signup",
            json={"full_name": "X", "email": "not-an-email", "password": "short"},
        ).status_code
        == 422
    )
    assert (
        client.post(
            "/api/v1/auth/login",
            json={"email": "errors@example.com", "password": "wrongpassword"},
        ).status_code
        == 401
    )

    # Invalid / expired authentication -> 401
    assert (
        client.get("/api/v1/projects", headers={"Authorization": "Bearer invalid-token"}).status_code
        == 401
    )
    with session_factory() as db:
        sess = db.scalars(
            select(UserSession).where(UserSession.token == user["access_token"])
        ).first()
        assert sess is not None
        sess.expires_at = datetime.now(timezone.utc) - timedelta(minutes=5)
        db.commit()
    assert client.get("/api/v1/projects", headers=headers).status_code == 401

    # Log back in for remaining checks
    headers = {
        "Authorization": f"Bearer {client.post('/api/v1/auth/login', json={'email': 'errors@example.com', 'password': 'securepass123'}).json()['access_token']}"
    }

    # Empty project description -> 422
    assert (
        client.post(
            "/api/v1/projects/analyze",
            json={"project_name": "Empty", "description": "   "},
            headers=headers,
        ).status_code
        == 422
    )

    # Create valid project and test incomplete workflow errors
    pid = client.post(
        "/api/v1/projects/analyze",
        json={
            "project_name": "Incomplete Flow",
            "description": "Users can browse items and maybe pay online.",
        },
        headers=headers,
    ).json()["project_id"]

    # Generating form with 0 approved questions -> 400
    assert client.post(f"/api/v1/projects/{pid}/form", headers=headers).status_code == 400
    # Reanalyzing with 0 client responses -> 404/400
    assert client.post(f"/api/v1/projects/{pid}/reanalyze", headers=headers).status_code in {400, 404}
    # Getting report before generating -> 404
    assert client.get(f"/api/v1/projects/{pid}/report", headers=headers).status_code == 404

    # Approve 1 question, generate form, create link
    qs = client.get(f"/api/v1/projects/{pid}/questions", headers=headers).json()
    client.patch(
        f"/api/v1/projects/{pid}/questions/{qs[0]['id']}/status",
        json={"status": "Approved"},
        headers=headers,
    )
    form = client.post(f"/api/v1/projects/{pid}/form", headers=headers).json()
    token = client.post(f"/api/v1/projects/{pid}/form/link", headers=headers).json()["public_token"]

    # Invalid shareable link -> 404
    assert client.get("/api/v1/public/forms/nonexistent-token-xyz").status_code == 404

    # Missing required answers on public form submission -> 400/422
    assert (
        client.post(
            f"/api/v1/public/forms/{token}/submit",
            json={"answers": [{"question_id": form["questions"][0]["id"], "answer": "   "}]},
        ).status_code
        in {400, 422}
    )

    # Valid submission followed by duplicate submission -> 409
    first_fq = form["questions"][0]
    first_opts = first_fq.get("options") or []
    if first_fq["field_type"] == "Single choice" and first_opts:
        valid_payload = {"question_id": first_fq["id"], "answer": first_opts[0]}
        dup_payload = {"question_id": first_fq["id"], "answer": first_opts[-1] if len(first_opts) > 1 else first_opts[0]}
    elif first_fq["field_type"] == "Multiple choice" and first_opts:
        valid_payload = {"question_id": first_fq["id"], "answer": [first_opts[0]]}
        dup_payload = {"question_id": first_fq["id"], "answer": [first_opts[-1]]}
    elif first_fq["field_type"] == "Yes/No":
        valid_payload = {"question_id": first_fq["id"], "answer": "Yes"}
        dup_payload = {"question_id": first_fq["id"], "answer": "No"}
    else:
        valid_payload = {"question_id": first_fq["id"], "answer": "Stripe"}
        dup_payload = {"question_id": first_fq["id"], "answer": "PayPal"}

    assert (
        client.post(
            f"/api/v1/public/forms/{token}/submit",
            json={"answers": [valid_payload]},
        ).status_code
        == 201
    )
    assert (
        client.post(
            f"/api/v1/public/forms/{token}/submit",
            json={"answers": [dup_payload]},
        ).status_code
        == 409
    )

    # Duplicate report generation without regenerate=true -> 409
    assert client.post(f"/api/v1/projects/{pid}/report", headers=headers).status_code == 201
    assert client.post(f"/api/v1/projects/{pid}/report", headers=headers).status_code == 409

    # Deactivated shareable link -> 410 Gone
    assert client.patch(f"/api/v1/projects/{pid}/form/link/deactivate", headers=headers).status_code == 200
    assert client.get(f"/api/v1/public/forms/{token}").status_code == 410
