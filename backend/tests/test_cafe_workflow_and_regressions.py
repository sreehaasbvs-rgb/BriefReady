from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app.classification.classifier import classify_requirements
from app.database.session import create_db_engine, get_db, init_db
from app.extraction.extractor import extract_requirements
from app.main import app
from app.nlp.preprocessing import preprocess_description
from app.services.reanalysis_service import interpret_answer_in_context


CAFE_BRIEF = (
    "I own a small cafe and I want a website for my business. "
    "I want customers to see our menu, know our prices and location, and order food online. "
    "The website should look attractive and work properly on mobile phones. "
    "I also want to be able to update the menu whenever needed. "
    "I don't have a fixed budget yet, but I would like to launch it as soon as possible."
)


@pytest.fixture()
def client(tmp_path: Path):
    """Provide an authenticated FastAPI TestClient with an isolated SQLite DB."""
    db_file = tmp_path / "test_cafe_workflow.db"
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
                "full_name": "BA Tester",
                "email": "ba@example.com",
                "password": "password123",
            },
        )
        test_client.headers.update(
            {"Authorization": f"Bearer {signup.json()['access_token']}"}
        )
        yield test_client

    app.dependency_overrides.clear()
    test_engine.dispose()


def test_domain_and_hosting_never_classified_as_user_access() -> None:
    stmt, cat, is_excluded = interpret_answer_in_context(
        "Do you already have a website domain or hosting account?",
        "No, I need help setting this up",
    )
    assert cat == "Infrastructure"
    assert not is_excluded
    assert "user access" not in stmt.lower()
    assert "hosting" in stmt.lower() or "domain" in stmt.lower()


def test_context_aware_classification_across_domains() -> None:
    brief = (
        "We are a clinic building a patient booking portal. "
        "Patients can schedule appointments online. "
        "Use a clean minimalist layout with warm colors. "
        "Deploy on AWS with HTTPS encryption. "
        "We must comply with HIPAA and launch within 6 weeks."
    )
    extracted = extract_requirements(preprocess_description(brief))
    classified = classify_requirements(extracted)["classified_requirements"]
    categories = {item["category"] for item in classified}

    assert "Functional" in categories
    assert "UI/UX" in categories
    assert "Infrastructure" in categories
    assert "Constraint" in categories


def test_cafe_end_to_end_workflow_no_duplicates_and_grouped_roadmap(client: TestClient) -> None:
    # 1. Initial brief submission
    analyze_resp = client.post(
        "/api/v1/projects/analyze",
        json={"project_name": "Sunny Cafe Website", "description": CAFE_BRIEF},
    )
    assert analyze_resp.status_code == 200
    analysis = analyze_resp.json()
    project_id = analysis["project_id"]

    # Atomic extraction split menu, prices/location, and online ordering
    req_statements = [r["statement"].lower() for r in analysis["extracted_requirements"]]
    assert any("menu" in s for s in req_statements)
    assert any("order food online" in s for s in req_statements)

    # 2. Clarification questions should not parrot raw sentences
    questions = analysis["clarification_questions"]
    assert len(questions) >= 2
    for q in questions:
        assert "could you describe what you would like this part to look like or do" not in q["question_text"].lower()
        assert q["question_text"].endswith("?")

    # Approve all generated questions
    for q in questions:
        patch_resp = client.patch(
            f"/api/v1/projects/{project_id}/questions/{q['id']}/status",
            json={"status": "Approved"},
        )
        assert patch_resp.status_code == 200

    # 3. Form generation and client submission
    form_resp = client.post(f"/api/v1/projects/{project_id}/form")
    assert form_resp.status_code == 201
    token = client.post(f"/api/v1/projects/{project_id}/form/link").json()["public_token"]
    public_form = client.get(f"/api/v1/public/forms/{token}").json()

    answers = []
    for fq in public_form["questions"]:
        q_lower = fq["question_text"].lower()
        if "domain" in q_lower or "hosting" in q_lower:
            ans = "No, I need help setting this up"
        elif "visual style" in q_lower or "color" in q_lower:
            ans = "Warm and welcoming"
        elif "admin dashboard" in q_lower or "update" in q_lower:
            ans = "Yes, via an easy-to-use admin dashboard"
        elif "pay" in q_lower:
            ans = ["Credit or debit card", "Cash on delivery"]
        elif fq["field_type"] == "Single choice" and fq.get("options"):
            ans = fq["options"][0]
        elif fq["field_type"] == "Multiple choice" and fq.get("options"):
            ans = [fq["options"][0]]
        elif fq["field_type"] == "Yes/No":
            ans = True
        else:
            ans = "Customers should be able to order for pickup or local delivery."
        answers.append({"question_id": fq["question_id"], "answer": ans})

    submit_resp = client.post(
        f"/api/v1/public/forms/{token}/submit",
        json={"answers": answers},
    )
    assert submit_resp.status_code == 201

    # 4. Post-clarification reanalysis
    reanalysis_resp = client.post(f"/api/v1/projects/{project_id}/reanalyze")
    assert reanalysis_resp.status_code == 200
    reanalysis = reanalysis_resp.json()

    # Original evidence preserved
    for req in reanalysis["updated_requirements"]:
        assert req["supporting_evidence"]

    # 5. Execution report generation
    report_resp = client.post(
        f"/api/v1/projects/{project_id}/report",
        json={"project_name": "Sunny Cafe Website"},
    )
    assert report_resp.status_code == 201
    report = report_resp.json()["report"]

    # No "Configure user access model: No, I need help setting this up" misclassification
    all_func_stmts = [r["statement"].lower() for r in report["functional_requirements"]]
    assert not any("configure user access model: no, i need help" in s for s in all_func_stmts)

    # Infrastructure requirement properly routed under technical_requirements
    infra_stmts = [
        i["statement"].lower()
        for i in report["technical_requirements"].get("infrastructure_and_deployment", [])
    ]
    assert any("hosting" in s or "domain" in s for s in infra_stmts)

    # No duplicate functional requirements
    assert len(all_func_stmts) == len(set(all_func_stmts))

    # Grouped roadmap rather than 1 task per sentence
    tasks = report["development_tasks"]
    assert tasks[0]["phase"] == "Setup"
    assert tasks[-1]["phase"] == "Verification & Deployment"
    assert len(tasks) <= 9
    for task in tasks:
        assert "?" not in task["title"]
        assert "->" not in task["title"]


def test_reanalysis_preserves_confirmed_requirements_across_multiple_rounds(client: TestClient) -> None:
    analyze_resp = client.post(
        "/api/v1/projects/analyze",
        json={"description": "Build a SaaS analytics dashboard. Make it modern and nice."},
    )
    project_id = analyze_resp.json()["project_id"]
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
        if fq["field_type"] == "Single choice" and fq.get("options"):
            answers.append({"question_id": fq["question_id"], "answer": fq["options"][0]})
        elif fq["field_type"] == "Multiple choice" and fq.get("options"):
            answers.append({"question_id": fq["question_id"], "answer": [fq["options"][0]]})
        elif fq["field_type"] == "Yes/No":
            answers.append({"question_id": fq["question_id"], "answer": True})
        else:
            answers.append({"question_id": fq["question_id"], "answer": "Use clean minimalist light mode."})

    client.post(f"/api/v1/public/forms/{token}/submit", json={"answers": answers})
    first_reanalysis = client.post(f"/api/v1/projects/{project_id}/reanalyze").json()
    second_reanalysis = client.post(f"/api/v1/projects/{project_id}/reanalyze").json()

    first_confirmed = {
        r["requirement_text"]
        for r in first_reanalysis["updated_requirements"]
        if r["validation_status"] in {"Confirmed", "Supported"}
    }
    second_confirmed = {
        r["requirement_text"]
        for r in second_reanalysis["updated_requirements"]
        if r["validation_status"] in {"Confirmed", "Supported"}
    }
    assert first_confirmed.issubset(second_confirmed)
