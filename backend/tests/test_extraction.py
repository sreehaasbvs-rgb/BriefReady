from app.extraction.extractor import extract_requirements
from app.nlp.preprocessing import preprocess_description


def test_extract_multiple_requirements() -> None:
    description = (
        "Users must be able to register with email. "
        "Admins can manage user roles; the system must log all changes."
    )
    preprocessed = preprocess_description(description)
    result = extract_requirements(preprocessed)

    assert result["original_text"] == description
    assert result["total_requirements"] == 3
    assert result["requirements"] == [
        {
            "id": "REQ-001",
            "statement": "Users must be able to register with email.",
            "source_sentence": "Users must be able to register with email.",
        },
        {
            "id": "REQ-002",
            "statement": "Admins can manage user roles",
            "source_sentence": "Admins can manage user roles; the system must log all changes.",
        },
        {
            "id": "REQ-003",
            "statement": "the system must log all changes.",
            "source_sentence": "Admins can manage user roles; the system must log all changes.",
        },
    ]


def test_extract_single_requirement() -> None:
    description = "The platform must support email, SMS, and push notifications."
    preprocessed = preprocess_description(description)
    result = extract_requirements(preprocessed)

    assert result["total_requirements"] == 1
    assert result["requirements"] == [
        {
            "id": "REQ-001",
            "statement": "The platform must support email, SMS, and push notifications.",
            "source_sentence": "The platform must support email, SMS, and push notifications.",
        }
    ]


def test_extract_empty_input() -> None:
    preprocessed_empty = preprocess_description("")
    assert extract_requirements(preprocessed_empty) == {
        "original_text": "",
        "requirements": [],
        "total_requirements": 0,
    }

    assert extract_requirements({}) == {
        "original_text": "",
        "requirements": [],
        "total_requirements": 0,
    }

    assert extract_requirements(None) == {
        "original_text": "",
        "requirements": [],
        "total_requirements": 0,
    }


def test_extract_duplicate_requirements() -> None:
    description = "Users must log in. Users must log in! users must log in"
    preprocessed = preprocess_description(description)
    result = extract_requirements(preprocessed)

    assert result["total_requirements"] == 1
    assert result["requirements"] == [
        {
            "id": "REQ-001",
            "statement": "Users must log in.",
            "source_sentence": "Users must log in.",
        }
    ]


def test_extract_requirements_with_negations() -> None:
    description = (
        "Users must not delete audit logs. "
        "The system cannot store plain-text passwords without encryption."
    )
    preprocessed = preprocess_description(description)
    result = extract_requirements(preprocessed)

    assert result["total_requirements"] == 2
    assert result["requirements"][0]["statement"] == "Users must not delete audit logs."
    assert result["requirements"][1]["statement"] == (
        "The system cannot store plain-text passwords without encryption."
    )


def test_extract_preserves_original_evidence() -> None:
    description = "Users should not share accounts, and admins can only view audit logs."
    preprocessed = preprocess_description(description)
    result = extract_requirements(preprocessed)

    assert result["total_requirements"] == 2
    for req in result["requirements"]:
        assert req["source_sentence"] == description
