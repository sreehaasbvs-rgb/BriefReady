from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app.database.session import create_db_engine, get_db, init_db
from app.main import app


@pytest.fixture()
def auth_client(tmp_path: Path):
    """Provide an unauthenticated TestClient backed by a temporary SQLite database."""
    db_file = tmp_path / "test_auth.db"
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
        yield client

    app.dependency_overrides.clear()
    test_engine.dispose()


def test_signup_login_profile_and_logout_flow(auth_client: TestClient) -> None:
    # Unauthenticated request to protected route must fail with 401
    unauth = auth_client.post("/api/v1/projects/analyze", json={"description": "Build an app."})
    assert unauth.status_code == 401

    # Signup
    signup_resp = auth_client.post(
        "/api/v1/auth/signup",
        json={
            "full_name": "Laasya Developer",
            "email": "laasya@example.com",
            "password": "securepassword123",
        },
    )
    assert signup_resp.status_code == 201
    signup_data = signup_resp.json()
    assert signup_data["user"]["email"] == "laasya@example.com"
    assert signup_data["access_token"]

    # Duplicate email rejected
    dup_resp = auth_client.post(
        "/api/v1/auth/signup",
        json={
            "full_name": "Duplicate",
            "email": "laasya@example.com",
            "password": "securepassword123",
        },
    )
    assert dup_resp.status_code == 409

    # Wrong password rejected
    bad_login = auth_client.post(
        "/api/v1/auth/login",
        json={"email": "laasya@example.com", "password": "wrongpassword"},
    )
    assert bad_login.status_code == 401

    # Valid login with remember_me
    login_resp = auth_client.post(
        "/api/v1/auth/login",
        json={
            "email": "laasya@example.com",
            "password": "securepassword123",
            "remember_me": True,
        },
    )
    assert login_resp.status_code == 200
    token = login_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Profile retrieval & update
    me_resp = auth_client.get("/api/v1/auth/me", headers=headers)
    assert me_resp.status_code == 200
    assert me_resp.json()["full_name"] == "Laasya Developer"

    patch_resp = auth_client.patch(
        "/api/v1/auth/me",
        json={"full_name": "Laasya Nidhi"},
        headers=headers,
    )
    assert patch_resp.status_code == 200
    assert patch_resp.json()["full_name"] == "Laasya Nidhi"

    # Protected route succeeds with valid token
    analyze_resp = auth_client.post(
        "/api/v1/projects/analyze",
        json={"description": "Users must log in with email."},
        headers=headers,
    )
    assert analyze_resp.status_code == 200

    # Logout revokes token
    logout_resp = auth_client.post("/api/v1/auth/logout", headers=headers)
    assert logout_resp.status_code == 200

    after_logout = auth_client.get("/api/v1/auth/me", headers=headers)
    assert after_logout.status_code == 401


def test_public_client_form_remains_unauthenticated(auth_client: TestClient) -> None:
    signup_resp = auth_client.post(
        "/api/v1/auth/signup",
        json={
            "full_name": "Freelancer One",
            "email": "freelancer@example.com",
            "password": "securepassword123",
        },
    )
    headers = {"Authorization": f"Bearer {signup_resp.json()['access_token']}"}

    pid = auth_client.post(
        "/api/v1/projects/analyze",
        json={"description": "Make it modern and nice."},
        headers=headers,
    ).json()["project_id"]

    questions = auth_client.get(f"/api/v1/projects/{pid}/questions", headers=headers).json()
    auth_client.patch(
        f"/api/v1/projects/{pid}/questions/{questions[0]['id']}/status",
        json={"status": "Approved"},
        headers=headers,
    )
    auth_client.post(f"/api/v1/projects/{pid}/form", headers=headers)
    token = auth_client.post(
        f"/api/v1/projects/{pid}/form/link", headers=headers
    ).json()["public_token"]

    # Client accesses and submits form WITHOUT Authorization header
    public_get = auth_client.get(f"/api/v1/public/forms/{token}")
    assert public_get.status_code == 200
    qid = public_get.json()["questions"][0]["question_id"]

    public_submit = auth_client.post(
        f"/api/v1/public/forms/{token}/submit",
        json={"answers": [{"question_id": qid, "answer": "Clean editorial layout"}]},
    )
    assert public_submit.status_code == 201


def test_live_demo_account_login(auth_client: TestClient) -> None:
    bad_demo = auth_client.post(
        "/api/v1/auth/login",
        json={"email": "demo@briefready.ai", "password": "WrongPassword1"},
    )
    assert bad_demo.status_code == 401

    demo_resp = auth_client.post(
        "/api/v1/auth/login",
        json={"email": "demo@briefready.ai", "password": "Demo@1234"},
    )
    assert demo_resp.status_code == 200
    data = demo_resp.json()
    assert data["user"]["email"] == "demo@briefready.ai"
    assert data["access_token"]

    me_resp = auth_client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {data['access_token']}"},
    )
    assert me_resp.status_code == 200
    assert me_resp.json()["email"] == "demo@briefready.ai"


def test_startup_demo_user_seed_is_idempotent(tmp_path: Path) -> None:
    from sqlalchemy import select
    from app.main import ensure_demo_user
    from app.models.project import User

    db_file = tmp_path / "test_seed_demo.db"
    test_engine = create_db_engine(f"sqlite:///{db_file}")
    init_db(target_engine=test_engine)
    session_factory = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

    ensure_demo_user(session_factory=session_factory)
    ensure_demo_user(session_factory=session_factory)

    with session_factory() as db:
        users = db.scalars(select(User).where(User.email == "demo@briefready.ai")).all()
        assert len(users) == 1
        assert users[0].full_name == "Demo User"

    test_engine.dispose()
