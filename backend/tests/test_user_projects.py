from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import sessionmaker

from app.database.session import create_db_engine, get_db, init_db
from app.main import app
from app.models.project import (
    ClarificationQuestion,
    Project,
    Requirement,
)


@pytest.fixture()
def isolated_app_client(tmp_path: Path):
    """Provide a TestClient backed by an isolated temporary SQLite database."""
    db_file = tmp_path / "test_user_projects.db"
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


def _register_and_get_headers(client: TestClient, name: str, email: str) -> dict[str, str]:
    resp = client.post(
        "/api/v1/auth/signup",
        json={"full_name": name, "email": email, "password": "securepassword123"},
    )
    assert resp.status_code == 201
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


def test_user_project_isolation_search_filter_and_persistence(isolated_app_client) -> None:
    client, _ = isolated_app_client
    alice_headers = _register_and_get_headers(client, "Alice Studio", "alice@example.com")
    bob_headers = _register_and_get_headers(client, "Bob Agency", "bob@example.com")

    # Alice creates two projects
    a1 = client.post(
        "/api/v1/projects/analyze",
        json={
            "project_name": "Jewelry E-Commerce",
            "description": "Build an e-commerce store to sell handmade jewelry online.",
        },
        headers=alice_headers,
    )
    assert a1.status_code == 200
    a1_id = a1.json()["project_id"]

    a2 = client.post(
        "/api/v1/projects/analyze",
        json={
            "project_name": "Yoga Booking",
            "description": "Build a booking portal for a yoga studio.",
        },
        headers=alice_headers,
    )
    assert a2.status_code == 200
    a2_id = a2.json()["project_id"]

    # Bob creates one project
    b1 = client.post(
        "/api/v1/projects/analyze",
        json={
            "project_name": "Bob Portfolio",
            "description": "Build a personal photography portfolio website.",
        },
        headers=bob_headers,
    )
    assert b1.status_code == 200
    b1_id = b1.json()["project_id"]

    # Alice sees only her 2 projects; Bob sees only his 1 project
    alice_list = client.get("/api/v1/projects", headers=alice_headers).json()
    bob_list = client.get("/api/v1/projects", headers=bob_headers).json()
    assert {p["id"] for p in alice_list} == {a1_id, a2_id}
    assert {p["id"] for p in bob_list} == {b1_id}

    # Search and sorting on Alice's projects
    searched = client.get("/api/v1/projects?search=Jewelry", headers=alice_headers).json()
    assert [p["id"] for p in searched] == [a1_id]

    sorted_asc = client.get(
        "/api/v1/projects?sort_by=name&order=asc", headers=alice_headers
    ).json()
    assert [p["name"] for p in sorted_asc] == ["Jewelry E-Commerce", "Yoga Booking"]

    # Direct cross-user access must be rejected with 403 Forbidden
    assert client.get(f"/api/v1/projects/{a1_id}", headers=bob_headers).status_code == 403
    assert client.get(f"/api/v1/projects/{a1_id}/questions", headers=bob_headers).status_code == 403
    assert client.post(f"/api/v1/projects/{a1_id}/form", headers=bob_headers).status_code == 403
    assert client.post(f"/api/v1/projects/{a1_id}/reanalyze", headers=bob_headers).status_code == 403
    assert client.post(f"/api/v1/projects/{a1_id}/report", headers=bob_headers).status_code == 403
    assert client.delete(f"/api/v1/projects/{a1_id}", headers=bob_headers).status_code == 403

    # Alice logs out and logs back in -> her projects and data remain intact
    client.post("/api/v1/auth/logout", headers=alice_headers)
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": "alice@example.com", "password": "securepassword123"},
    )
    assert login_resp.status_code == 200
    alice_new_headers = {"Authorization": f"Bearer {login_resp.json()['access_token']}"}

    persisted_list = client.get("/api/v1/projects", headers=alice_new_headers).json()
    assert {p["id"] for p in persisted_list} == {a1_id, a2_id}

    detail = client.get(f"/api/v1/projects/{a1_id}", headers=alice_new_headers)
    assert detail.status_code == 200
    assert detail.json()["project"]["name"] == "Jewelry E-Commerce"
    assert len(detail.json()["requirements"]) >= 1


def test_project_deletion_cascades_cleanly(isolated_app_client) -> None:
    client, session_factory = isolated_app_client
    headers = _register_and_get_headers(client, "Del User", "del@example.com")

    created = client.post(
        "/api/v1/projects/analyze",
        json={
            "project_name": "Temp Project",
            "description": "Users must register with email. Make it modern.",
        },
        headers=headers,
    ).json()
    pid = created["project_id"]

    del_resp = client.delete(f"/api/v1/projects/{pid}", headers=headers)
    assert del_resp.status_code == 200

    assert client.get(f"/api/v1/projects/{pid}", headers=headers).status_code == 404
    assert client.get("/api/v1/projects", headers=headers).json() == []

    with session_factory() as db:
        assert db.get(Project, pid) is None
        assert list(db.scalars(select(Requirement).where(Requirement.project_id == pid)).all()) == []
        assert (
            list(
                db.scalars(
                    select(ClarificationQuestion).where(ClarificationQuestion.project_id == pid)
                ).all()
            )
            == []
        )


def test_legacy_unowned_project_migrated_safely_to_original_user(
    isolated_app_client,
) -> None:
    client, session_factory = isolated_app_client

    # Seed legacy projects created before user_id ownership existed (user_id=None)
    with session_factory() as db:
        legacy_1 = Project(
            name="Untitled Project",
            original_description="Legacy project one: build a portfolio.",
            user_id=None,
        )
        legacy_2 = Project(
            name="Untitled Project",
            original_description="Legacy project two: build an e-commerce store.",
            user_id=None,
        )
        db.add_all([legacy_1, legacy_2])
        db.commit()
        legacy_2_id = legacy_2.id

    # First user (original owner) signs up -> claims legacy projects
    laasya_headers = _register_and_get_headers(client, "Laasya", "laasya@example.com")
    # Second user signs up -> must NOT get access to legacy Project #2
    other_headers = _register_and_get_headers(client, "Other User", "other@example.com")

    laasya_proj2 = client.get(f"/api/v1/projects/{legacy_2_id}", headers=laasya_headers)
    assert laasya_proj2.status_code == 200
    assert "Legacy project two" in laasya_proj2.json()["project"]["name"]
    assert laasya_proj2.json()["project"]["original_description"] == (
        "Legacy project two: build an e-commerce store."
    )

    other_proj2 = client.get(f"/api/v1/projects/{legacy_2_id}", headers=other_headers)
    assert other_proj2.status_code == 403

    # Verify persistence after logout & login
    client.post("/api/v1/auth/logout", headers=laasya_headers)
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": "laasya@example.com", "password": "securepassword123"},
    )
    new_headers = {"Authorization": f"Bearer {login_resp.json()['access_token']}"}
    assert client.get(f"/api/v1/projects/{legacy_2_id}", headers=new_headers).status_code == 200
    assert len(client.get("/api/v1/projects", headers=new_headers).json()) == 2


def test_project_stage_progression_and_status_filter(isolated_app_client) -> None:
    client, session_factory = isolated_app_client
    headers = _register_and_get_headers(client, "Stage Tester", "stage@example.com")

    # 1. Draft project (created directly with no requirements/analysis yet)
    me = client.get("/api/v1/auth/me", headers=headers).json()
    with session_factory() as db:
        draft_proj = Project(
            name="Draft Brief",
            original_description="Initial rough notes.",
            user_id=me["id"],
        )
        db.add(draft_proj)
        db.commit()
        draft_id = draft_proj.id

    draft_list = client.get("/api/v1/projects?status=Draft", headers=headers).json()
    assert [p["id"] for p in draft_list] == [draft_id]
    assert draft_list[0]["status"] == "Draft"

    # 2. Analysis completed
    analyzed = client.post(
        "/api/v1/projects/analyze",
        json={
            "project_name": "Bakery Store",
            "description": "Users should browse cakes. Support fast delivery maybe.",
        },
        headers=headers,
    )
    assert analyzed.status_code == 200
    pid = analyzed.json()["project_id"]

    stage_now = client.get(f"/api/v1/projects?search=Bakery", headers=headers).json()[0]["status"]
    assert stage_now in {"Analysis completed", "Requirements reviewed"}

    # 3. Approve a question -> Questions approved
    questions = client.get(f"/api/v1/projects/{pid}/questions", headers=headers).json()
    assert len(questions) >= 1
    qid = questions[0]["id"]
    app_resp = client.patch(
        f"/api/v1/projects/{pid}/questions/{qid}/status",
        json={"status": "Approved"},
        headers=headers,
    )
    assert app_resp.status_code == 200
    assert client.get(
        "/api/v1/projects?status=Questions%20approved", headers=headers
    ).json()[0]["id"] == pid

    # 4. Generate form -> Client form generated
    form_resp = client.post(f"/api/v1/projects/{pid}/form", headers=headers)
    assert form_resp.status_code == 201
    assert client.get(
        "/api/v1/projects?status=Client%20form%20generated", headers=headers
    ).json()[0]["id"] == pid

    # 5. Generate shareable link -> Awaiting client response
    link_resp = client.post(f"/api/v1/projects/{pid}/form/link", headers=headers)
    assert link_resp.status_code == 200
    token = link_resp.json()["public_token"]
    assert client.get(
        "/api/v1/projects?status=Awaiting%20client%20response", headers=headers
    ).json()[0]["id"] == pid

    # 6. Client submits response -> Responses received
    form_q_id = form_resp.json()["questions"][0]["id"]
    sub_resp = client.post(
        f"/api/v1/public/forms/{token}/submit",
        json={"answers": [{"question_id": form_q_id, "answer": "Next-day local delivery."}]},
    )
    assert sub_resp.status_code == 201
    assert client.get(
        "/api/v1/projects?status=Responses%20received", headers=headers
    ).json()[0]["id"] == pid

    # 7. Run reanalysis -> Reanalysis completed
    re_resp = client.post(f"/api/v1/projects/{pid}/reanalyze", headers=headers)
    assert re_resp.status_code == 200
    assert client.get(
        "/api/v1/projects?status=Reanalysis%20completed", headers=headers
    ).json()[0]["id"] == pid

    # 8. Generate execution report -> Execution report generated
    rep_resp = client.post(f"/api/v1/projects/{pid}/report", headers=headers)
    assert rep_resp.status_code == 201
    final_items = client.get(
        "/api/v1/projects?status=Execution%20report%20generated", headers=headers
    ).json()
    assert final_items[0]["id"] == pid
    assert final_items[0]["progress_percent"] == 100

