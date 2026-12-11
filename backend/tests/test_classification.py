from app.classification.classifier import classify_requirements
from app.extraction.extractor import extract_requirements
from app.nlp.preprocessing import preprocess_description


def test_classify_functional_requirements() -> None:
    description = "Users must be able to register with email. Admins can manage user roles."
    extracted = extract_requirements(preprocess_description(description))
    result = classify_requirements(extracted)

    assert result["total_requirements"] == 2
    for item in result["classified_requirements"]:
        assert item["category"] == "Functional"
        assert item["reason"]


def test_classify_non_functional_requirements() -> None:
    description = (
        "The system cannot store plain-text passwords without encryption. "
        "The platform must maintain 99.9% uptime."
    )
    extracted = extract_requirements(preprocess_description(description))
    result = classify_requirements(extracted)

    assert result["total_requirements"] == 2
    for item in result["classified_requirements"]:
        assert item["category"] == "Non-functional"
        assert item["reason"]


def test_classify_unclear_requirements() -> None:
    description = "Make it modern and nice. Users can export PDFs fast."
    extracted = extract_requirements(preprocess_description(description))
    result = classify_requirements(extracted)

    assert result["total_requirements"] == 2
    for item in result["classified_requirements"]:
        assert item["category"] == "Unclear"
        assert item["reason"]


def test_classify_empty_input() -> None:
    assert classify_requirements(None) == {
        "original_text": "",
        "classified_requirements": [],
        "total_requirements": 0,
    }
    assert classify_requirements({}) == {
        "original_text": "",
        "classified_requirements": [],
        "total_requirements": 0,
    }

    empty_extracted = extract_requirements(preprocess_description(""))
    assert classify_requirements(empty_extracted) == {
        "original_text": "",
        "classified_requirements": [],
        "total_requirements": 0,
    }


def test_classify_multiple_requirements_and_preserve_ids_and_evidence() -> None:
    description = (
        "Users must log in; the dashboard must load within 2 seconds. "
        "Something good for the team."
    )
    extracted = extract_requirements(preprocess_description(description))
    result = classify_requirements(extracted)

    assert result["original_text"] == description
    assert result["total_requirements"] == 3

    items = result["classified_requirements"]
    assert [item["id"] for item in items] == ["REQ-001", "REQ-002", "REQ-003"]
    assert [item["category"] for item in items] == [
        "Functional",
        "Non-functional",
        "Unclear",
    ]
    assert items[0]["source_sentence"] == "Users must log in; the dashboard must load within 2 seconds."
    assert items[1]["source_sentence"] == "Users must log in; the dashboard must load within 2 seconds."
    assert items[2]["source_sentence"] == "Something good for the team."
