from app.classification.classifier import classify_requirements
from app.extraction.extractor import extract_requirements
from app.nlp.preprocessing import preprocess_description
from app.validation.validator import validate_requirements


def test_validate_supported_requirements() -> None:
    description = (
        "Users must be able to register with email. "
        "The platform must maintain 99.9% uptime."
    )
    classified = classify_requirements(
        extract_requirements(preprocess_description(description))
    )
    result = validate_requirements(description, classified)

    assert result["total_requirements"] == 2
    for item in result["validated_requirements"]:
        assert item["status"] == "Supported"
        assert "directly supported" in item["explanation"].lower()


def test_validate_unsupported_requirements() -> None:
    description = "Users must be able to register with email."
    fabricated_classified = {
        "original_text": description,
        "classified_requirements": [
            {
                "id": "REQ-001",
                "statement": "The system must integrate with Salesforce.",
                "category": "Functional",
                "reason": "Describes system behavior.",
                "source_sentence": "The system must integrate with Salesforce.",
            },
            {
                "id": "REQ-002",
                "statement": "Users must not be able to register with email.",
                "category": "Functional",
                "reason": "Describes system behavior.",
                "source_sentence": "Users must be able to register with email.",
            },
        ],
        "total_requirements": 2,
    }

    result = validate_requirements(description, fabricated_classified)

    assert result["total_requirements"] == 2
    assert result["validated_requirements"][0]["status"] == "Unsupported"
    assert "not found" in result["validated_requirements"][0]["explanation"].lower()
    assert result["validated_requirements"][1]["status"] == "Unsupported"
    assert "negation" in result["validated_requirements"][1]["explanation"].lower()


def test_validate_ambiguous_evidence_needs_review() -> None:
    description = "Make it modern and nice. Maybe add some AI features."
    classified = classify_requirements(
        extract_requirements(preprocess_description(description))
    )
    result = validate_requirements(description, classified)

    assert result["total_requirements"] == 2
    for item in result["validated_requirements"]:
        assert item["status"] == "Needs Review"
        assert "review" in item["explanation"].lower()


def test_validate_empty_input() -> None:
    assert validate_requirements("", None) == {
        "original_text": "",
        "validated_requirements": [],
        "total_requirements": 0,
    }
    assert validate_requirements("", {}) == {
        "original_text": "",
        "validated_requirements": [],
        "total_requirements": 0,
    }

    empty_classified = classify_requirements(
        extract_requirements(preprocess_description(""))
    )
    assert validate_requirements("", empty_classified) == {
        "original_text": "",
        "validated_requirements": [],
        "total_requirements": 0,
    }


def test_validate_multiple_requirements_preserves_ids_and_evidence() -> None:
    description = (
        "Users must log in; the dashboard must load within 2 seconds. "
        "Something good for the team."
    )
    classified = classify_requirements(
        extract_requirements(preprocess_description(description))
    )
    classified["classified_requirements"].append(
        {
            "id": "REQ-004",
            "statement": "System must support blockchain payments.",
            "category": "Functional",
            "reason": "Describes system behavior.",
            "source_sentence": "System must support blockchain payments.",
        }
    )

    result = validate_requirements(description, classified)
    items = result["validated_requirements"]

    assert result["original_text"] == description
    assert result["total_requirements"] == 4
    assert [item["id"] for item in items] == ["REQ-001", "REQ-002", "REQ-003", "REQ-004"]
    assert [item["status"] for item in items] == [
        "Supported",
        "Supported",
        "Needs Review",
        "Unsupported",
    ]
    assert items[0]["source_sentence"] == "Users must log in; the dashboard must load within 2 seconds."
    assert items[1]["source_sentence"] == "Users must log in; the dashboard must load within 2 seconds."
    assert items[2]["source_sentence"] == "Something good for the team."
    assert items[3]["source_sentence"] == "System must support blockchain payments."
