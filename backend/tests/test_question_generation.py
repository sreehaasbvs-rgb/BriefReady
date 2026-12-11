from app.classification.classifier import classify_requirements
from app.extraction.extractor import extract_requirements
from app.extraction.missing_info import detect_missing_information
from app.generation.question_generator import generate_clarification_questions
from app.nlp.preprocessing import preprocess_description
from app.validation.validator import validate_requirements


def test_generate_questions_from_missing_information() -> None:
    description = "Build an e-commerce store to sell handmade jewelry online."
    extracted = extract_requirements(preprocess_description(description))
    classified = classify_requirements(extracted)
    validated = validate_requirements(description, classified)
    missing = detect_missing_information(description, extracted, classified)

    result = generate_clarification_questions(classified, validated, missing)

    assert result["total_questions"] > 0
    categories = {q["related_category"] for q in result["questions"]}
    assert "Payment requirements" in categories
    for q in result["questions"]:
        assert q["question"].endswith("?")
        assert q["status"] == "pending"
        assert q["editable"] is True


def test_generate_questions_from_unclear_requirements() -> None:
    description = "Make it modern and nice. Users can export PDFs fast."
    extracted = extract_requirements(preprocess_description(description))
    classified = classify_requirements(extracted)
    validated = validate_requirements(description, classified)

    result = generate_clarification_questions(classified=classified, validated=validated)

    assert result["total_questions"] == 2
    req_ids = [q["related_requirement_id"] for q in result["questions"]]
    assert req_ids == ["REQ-001", "REQ-002"]
    for q in result["questions"]:
        assert q["related_category"] is None
        assert q["question"].endswith("?")
        assert q["status"] == "pending"


def test_avoids_questions_for_clearly_understood_requirements() -> None:
    description = (
        "Users must be able to register with email. "
        "The platform must maintain 99.9% uptime."
    )
    extracted = extract_requirements(preprocess_description(description))
    classified = classify_requirements(extracted)
    validated = validate_requirements(description, classified)

    result = generate_clarification_questions(classified=classified, validated=validated)

    assert result == {"questions": [], "total_questions": 0}


def test_duplicate_question_prevention() -> None:
    classified = {
        "classified_requirements": [
            {
                "id": "REQ-001",
                "statement": "Make it modern and nice.",
                "category": "Unclear",
                "reason": "Lacks clear details.",
                "source_sentence": "Make it modern and nice.",
            }
        ]
    }
    validated = {
        "validated_requirements": [
            {
                "id": "REQ-001",
                "statement": "Make it modern and nice.",
                "category": "Unclear",
                "source_sentence": "Make it modern and nice.",
                "status": "Needs Review",
                "explanation": "Ambiguous requirement.",
            }
        ]
    }
    missing = {
        "missing_information": [
            {
                "item": "Payment methods",
                "category": "Payment requirements",
                "reason": "Missing payment details.",
                "suggested_question": "Which payment gateways should be supported?",
            },
            {
                "item": "Payment methods duplicate",
                "category": "Payment requirements",
                "reason": "Duplicate question.",
                "suggested_question": "Which payment gateways should be supported?",
            },
        ]
    }

    result = generate_clarification_questions(classified, validated, missing)
    assert result["total_questions"] == 2
    assert [q["id"] for q in result["questions"]] == ["Q-001", "Q-002"]


def test_empty_input() -> None:
    assert generate_clarification_questions() == {"questions": [], "total_questions": 0}
    assert generate_clarification_questions({}, {}, {}) == {
        "questions": [],
        "total_questions": 0,
    }


def test_unique_ids_traceability_status_and_question_marks() -> None:
    description = "Users must log in. Make it modern and nice."
    extracted = extract_requirements(preprocess_description(description))
    classified = classify_requirements(extracted)
    validated = validate_requirements(description, classified)
    missing = detect_missing_information(description, extracted, classified)

    result = generate_clarification_questions(classified, validated, missing)
    ids = [q["id"] for q in result["questions"]]

    assert len(ids) == len(set(ids))
    assert ids[0] == "Q-001"
    for q in result["questions"]:
        assert q["status"] == "pending"
        assert q["question"].endswith("?")
        assert q["reason"]
        assert q["related_requirement_id"] is not None or q["related_category"] is not None
