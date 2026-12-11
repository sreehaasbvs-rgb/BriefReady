import re
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app.classification.classifier import classify_requirements
from app.database.session import create_db_engine, get_db, init_db
from app.extraction.extractor import extract_requirements
from app.extraction.missing_info import detect_missing_information
from app.generation.question_generator import generate_clarification_questions
from app.main import app
from app.nlp.preprocessing import preprocess_description
from app.validation.validator import validate_requirements
from tests.eval_dataset import EVALUATION_DATASET

_TECHNICAL_JARGON_PATTERN = re.compile(
    r"\b(?:api|database|rbac|oauth|jwt|sqlite|postgresql|mysql|mongodb|backend|ssl|tls|ci/cd)\b",
    re.IGNORECASE,
)


@pytest.fixture()
def eval_client(tmp_path: Path):
    """Provide an isolated FastAPI TestClient for end-to-end AI quality evaluation."""
    db_file = tmp_path / "ai_eval.db"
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


def test_dataset_has_at_least_20_diverse_cases() -> None:
    assert len(EVALUATION_DATASET) >= 20
    project_types = {c["project_type"] for c in EVALUATION_DATASET}
    detail_levels = {c["detail_level"] for c in EVALUATION_DATASET}
    assert {"ecommerce", "booking", "educational", "portfolio", "management"} <= project_types
    assert {
        "very_vague",
        "moderate",
        "detailed",
        "contradictory",
        "incomplete",
        "non_technical",
    } <= detail_levels


@pytest.mark.parametrize("case", EVALUATION_DATASET, ids=[c["id"] for c in EVALUATION_DATASET])
def test_phase2_to_4_extraction_validation_missing_and_questions(case: dict) -> None:
    """Evaluate requirement extraction, validation, missing info, and questions per case."""
    preprocessed = preprocess_description(case["description"])
    extracted = extract_requirements(preprocessed)
    classified = classify_requirements(extracted)
    validated = validate_requirements(case["description"], classified)
    missing = detect_missing_information(case["description"], extracted, classified)
    questions = generate_clarification_questions(classified, validated, missing)

    reqs = validated["validated_requirements"]
    assert len(reqs) >= 1, f"{case['id']}: Expected at least 1 extracted requirement"

    # 1. Grounding & zero hallucinated/unsupported requirements
    assert all(r["status"] != "Unsupported" for r in reqs), (
        f"{case['id']}: Found Unsupported requirement in {reqs}"
    )

    # 2. Expected feature keyword coverage
    combined_req_text = " ".join(r["statement"].lower() for r in reqs)
    for kw in case["expected_feature_keywords"]:
        assert kw.lower() in combined_req_text, (
            f"{case['id']}: Missing expected keyword '{kw}' in {combined_req_text}"
        )

    # 3. Contradiction / ambiguity flagging
    if case["expected_unclear_or_conflict"]:
        assert any(
            r["status"] == "Needs Review" or r["category"] == "Unclear" for r in reqs
        ), f"{case['id']}: Expected ambiguous/conflicting requirement to be flagged"

    # 4. Missing information precision & recall
    detected_cats = {m["category"] for m in missing["missing_information"]}
    for expected_cat in case["expected_missing_categories"]:
        assert expected_cat in detected_cats, (
            f"{case['id']}: Expected missing category '{expected_cat}' not in {detected_cats}"
        )
    for unexpected_cat in case["unexpected_missing_categories"]:
        assert unexpected_cat not in detected_cats, (
            f"{case['id']}: Unexpected missing category '{unexpected_cat}' flagged in {detected_cats}"
        )

    # 5. Clarification question quality: non-duplication, simplicity, non-technical
    q_list = questions["questions"]
    normalized_qs = [q["question"].strip().lower() for q in q_list]
    assert len(normalized_qs) == len(set(normalized_qs)), (
        f"{case['id']}: Duplicate questions found: {normalized_qs}"
    )
    for q in q_list:
        assert q["question"].endswith("?")
        assert not _TECHNICAL_JARGON_PATTERN.search(q["question"]), (
            f"{case['id']}: Technical jargon in client question: {q['question']}"
        )


def test_phase5_and_6_end_to_end_reanalysis_and_report_integrity(eval_client: TestClient) -> None:
    """Evaluate reanalysis consistency and report non-hallucination across key cases."""
    signup = eval_client.post(
        "/api/v1/auth/signup",
        json={
            "full_name": "Eval Researcher",
            "email": "eval@example.com",
            "password": "securepassword123",
        },
    )
    assert signup.status_code == 201
    headers = {"Authorization": f"Bearer {signup.json()['access_token']}"}

    # Test across representative cases covering vague, moderate, detailed, non-technical, incomplete
    sample_cases = [
        c for c in EVALUATION_DATASET
        if c["id"] in {"CASE-01", "CASE-02", "CASE-03", "CASE-06", "CASE-15", "CASE-22"}
    ]

    for case in sample_cases:
        analyzed = eval_client.post(
            "/api/v1/projects/analyze",
            json={"project_name": case["title"], "description": case["description"]},
            headers=headers,
        )
        assert analyzed.status_code == 200
        pid = analyzed.json()["project_id"]

        # Approve all generated questions
        qs = eval_client.get(f"/api/v1/projects/{pid}/questions", headers=headers).json()
        if qs:
            for q in qs:
                eval_client.patch(
                    f"/api/v1/projects/{pid}/questions/{q['id']}/status",
                    json={"status": "Approved"},
                    headers=headers,
                )

            form = eval_client.post(f"/api/v1/projects/{pid}/form", headers=headers).json()
            token = eval_client.post(
                f"/api/v1/projects/{pid}/form/link", headers=headers
            ).json()["public_token"]

            answers = []
            for idx, fq in enumerate(form["questions"]):
                qid = fq.get("question_id") or fq["id"]
                ftype = fq.get("field_type", "Short text")
                opts = fq.get("options") or []

                # Leave the last question as 'Not sure yet' on CASE-02 to verify unresolved handling
                if case["id"] == "CASE-02" and idx == len(form["questions"]) - 1:
                    if ftype == "Multiple choice" and opts:
                        ans = "Not sure yet" if "Not sure yet" in opts else opts[0]
                        answers.append({"question_id": qid, "answer": [ans]})
                    elif ftype == "Single choice" and opts:
                        ans = "Not sure yet" if "Not sure yet" in opts else opts[0]
                        answers.append({"question_id": qid, "answer": ans})
                    else:
                        answers.append({"question_id": qid, "answer": "Not sure yet"})
                    continue

                matched_answer = "Confirmed during discovery"
                for cat_key, ans_val in case["client_answers"].items():
                    if cat_key.lower() in fq["question_text"].lower() or any(
                        w in fq["question_text"].lower()
                        for w in cat_key.lower().split()
                        if len(w) > 4
                    ):
                        matched_answer = ans_val
                        break

                if ftype == "Yes/No":
                    answers.append({"question_id": qid, "answer": "Yes", "additional_details": matched_answer})
                elif ftype == "Multiple choice" and opts:
                    if matched_answer in opts:
                        answers.append({"question_id": qid, "answer": [matched_answer]})
                    elif "Other" in opts:
                        answers.append({"question_id": qid, "answer": ["Other"], "other_text": matched_answer})
                    else:
                        answers.append({"question_id": qid, "answer": [opts[0]], "additional_details": matched_answer})
                elif ftype == "Single choice" and opts:
                    if matched_answer in opts:
                        answers.append({"question_id": qid, "answer": matched_answer})
                    elif "Other" in opts:
                        answers.append({"question_id": qid, "answer": "Other", "other_text": matched_answer})
                    else:
                        answers.append({"question_id": qid, "answer": opts[0], "additional_details": matched_answer})
                else:
                    answers.append({"question_id": qid, "answer": matched_answer})

            sub = eval_client.post(
                f"/api/v1/public/forms/{token}/submit",
                json={"answers": answers},
            )
            assert sub.status_code == 201

            reanalysis = eval_client.post(
                f"/api/v1/projects/{pid}/reanalyze", headers=headers
            )
            assert reanalysis.status_code == 200
            re_data = reanalysis.json()

            # Existing Supported requirements must remain Supported or Confirmed
            for ureq in re_data["updated_requirements"]:
                assert ureq["validation_status"] in {"Supported", "Confirmed", "Needs Review"}

            # Unsure answers on CASE-02 must remain flagged in updated_clarification_questions
            if case["id"] == "CASE-02":
                assert len(re_data["updated_clarification_questions"]) >= 1

        # Generate final execution report and verify zero invented technologies
        rep_resp = eval_client.post(
            f"/api/v1/projects/{pid}/report",
            json={"project_name": case["title"], "regenerate": False},
            headers=headers,
        )
        assert rep_resp.status_code == 201
        report = rep_resp.json()["report"]

        for required_key in (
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
        ):
            assert required_key in report

        reported_techs = {
            t["technology"].lower() for t in report["technical_requirements"]["technologies"]
        }
        for forbidden in case["forbidden_technologies"]:
            assert forbidden.lower() not in reported_techs, (
                f"{case['id']}: Report invented forbidden technology '{forbidden}'"
            )

        for rec in report["ai_recommendations"]:
            assert rec["is_client_confirmed"] is False


def test_payment_detection_avoids_work_order_false_positives() -> None:
    """Non-commerce mentions of 'orders' must not trigger Payment requirements."""
    non_commerce = detect_missing_information(
        "Technicians track repair work orders and update maintenance logs."
    )
    cats = {m["category"] for m in non_commerce["missing_information"]}
    assert "Payment requirements" not in cats

    commerce = detect_missing_information(
        "Authors set prices and readers pay online for digital books."
    )
    commerce_cats = {m["category"] for m in commerce["missing_information"]}
    assert "Payment requirements" in commerce_cats

