from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app.database.session import create_db_engine, get_db, init_db
from app.main import app


@pytest.fixture()
def client(tmp_path: Path):
    """Provide an authenticated FastAPI TestClient backed by an isolated SQLite DB."""
    db_file = tmp_path / "test_post_approval_impact.db"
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
        signup = test_client.post(
            "/api/v1/auth/signup",
            json={
                "full_name": "Impact Reviewer",
                "email": "impact@example.com",
                "password": "password123",
            },
        )
        test_client.headers.update(
            {"Authorization": f"Bearer {signup.json()['access_token']}"}
        )
        yield test_client

    app.dependency_overrides.clear()
    test_engine.dispose()


def test_post_approval_diff_and_roadmap_impact_mapping(client: TestClient) -> None:
    brief = (
        "Users must register and log in with email. "
        "Customers can view our catalog and place orders online. "
        "Support UPI payments and WhatsApp notifications. "
        "Deploy on AWS with HTTPS encryption."
    )
    analyze_resp = client.post(
        "/api/v1/projects/analyze",
        json={"project_name": "Impact Store", "description": brief},
    )
    assert analyze_resp.status_code == 200
    project_id = analyze_resp.json()["project_id"]

    # Generate initial report before edits
    init_report = client.post(f"/api/v1/projects/{project_id}/report")
    assert init_report.status_code == 201
    assert init_report.json()["impacted_tasks"] == []

    # Approve / sign off requirements baseline
    approve_resp = client.post(
        f"/api/v1/projects/{project_id}/requirements/approve",
        json={"signed_off_by": "Priya (Client)"},
    )
    assert approve_resp.status_code == 200
    approve_data = approve_resp.json()
    assert approve_data["has_baseline"] is True
    assert approve_data["signed_off_by"] == "Priya (Client)"
    assert approve_data["has_post_approval_changes"] is False
    assert approve_data["total_changes"] == 0

    project_data = client.get(f"/api/v1/projects/{project_id}").json()
    reqs = project_data["requirements"]
    assert len(reqs) >= 3

    auth_req = next(r for r in reqs if "log in" in r["requirement_text"].lower() or "register" in r["requirement_text"].lower())
    pay_req = next(r for r in reqs if "upi" in r["requirement_text"].lower())
    deploy_req = next(r for r in reqs if "aws" in r["requirement_text"].lower() or "https" in r["requirement_text"].lower())

    # 1. Modify signed-off auth requirement text & priority -> impacts T-02 and T-05
    patch_auth = client.patch(
        f"/api/v1/projects/{project_id}/requirements/{auth_req['id']}",
        json={
            "requirement_text": "Users must log in with phone OTP and role-based permissions.",
            "priority": "High",
        },
    )
    assert patch_auth.status_code == 200
    patch_auth_body = patch_auth.json()
    mod_items = patch_auth_body["impact_tracking"]["diff"]["modified"]
    assert len(mod_items) == 1
    assert mod_items[0]["before"]["requirement_text"] == auth_req["requirement_text"]
    assert mod_items[0]["after"]["requirement_text"] == "Users must log in with phone OTP and role-based permissions."
    assert mod_items[0]["before"]["priority"] == "Medium"
    assert mod_items[0]["after"]["priority"] == "High"
    assert "T-02" in mod_items[0]["impacted_task_ids"]
    assert "T-05" in mod_items[0]["impacted_task_ids"]

    # 2. Add new database/migration requirement -> records added diff + impacts T-01
    add_db = client.post(
        f"/api/v1/projects/{project_id}/requirements",
        json={
            "requirement_text": "Migrate legacy inventory database tables from PostgreSQL CSV dumps.",
            "category": "Technical",
            "priority": "High",
        },
    )
    assert add_db.status_code == 201
    add_body = add_db.json()
    added_items = add_body["impact_tracking"]["diff"]["added"]
    assert len(added_items) == 1
    assert added_items[0]["before"] is None
    assert "PostgreSQL" in added_items[0]["after"]["requirement_text"]
    assert "T-01" in added_items[0]["impacted_task_ids"]

    # 3. Delete payment requirement -> records removed diff + impacts T-04
    del_pay = client.delete(f"/api/v1/projects/{project_id}/requirements/{pay_req['id']}")
    assert del_pay.status_code == 200
    del_body = del_pay.json()
    removed_items = del_body["impact_tracking"]["diff"]["removed"]
    assert len(removed_items) == 1
    assert removed_items[0]["before"]["requirement_text"] == pay_req["requirement_text"]
    assert removed_items[0]["after"] is None
    assert "T-04" in removed_items[0]["impacted_task_ids"]

    # 4. Also edit AWS/deploy requirement category/text -> verifies impact persists cleanly
    patch_dep = client.patch(
        f"/api/v1/projects/{project_id}/requirements/{deploy_req['id']}",
        json={"requirement_text": "Deploy on AWS with encrypted backup storage and database replication."},
    )
    assert patch_dep.status_code == 200

    # 5. GET /requirements/impact and GET /projects/{id} return full diff + impacted_tasks
    impact_resp = client.get(f"/api/v1/projects/{project_id}/requirements/impact")
    assert impact_resp.status_code == 200
    impact = impact_resp.json()
    assert impact["has_post_approval_changes"] is True
    assert impact["total_changes"] == 4
    impacted_ids = {t["task_id"]: t for t in impact["impacted_tasks"]}
    assert {"T-01", "T-02", "T-04", "T-05"}.issubset(set(impacted_ids.keys()))
    assert all(t["reason"] for t in impact["impacted_tasks"])

    # 6. GET /report dynamically highlights affected roadmap tasks T-01..T-05
    live_report_resp = client.get(f"/api/v1/projects/{project_id}/report")
    assert live_report_resp.status_code == 200
    live_report = live_report_resp.json()
    assert live_report["impact_tracking"]["has_post_approval_changes"] is True
    assert len(live_report["impacted_tasks"]) >= 4
    flagged_tasks = [
        task for task in live_report["report"]["development_tasks"] if task.get("is_impacted")
    ]
    assert len(flagged_tasks) >= 2
    assert any(t["task_id"] == "T-01" and t.get("impact_reason") for t in flagged_tasks)
    assert any(t["task_id"] == "T-02" and t.get("impact_reason") for t in flagged_tasks)

    # 7. Re-approving updated baseline resets pending post-approval diff count to 0
    reapprove = client.post(f"/api/v1/projects/{project_id}/requirements/approve")
    assert reapprove.status_code == 200
    assert reapprove.json()["has_post_approval_changes"] is False
    assert reapprove.json()["total_changes"] == 0
