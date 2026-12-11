from app.classification.classifier import classify_requirements
from app.extraction.extractor import extract_requirements
from app.extraction.missing_info import detect_missing_information
from app.nlp.preprocessing import preprocess_description


def test_missing_info_ecommerce_project() -> None:
    description = "Build an e-commerce store to sell handmade jewelry online."
    extracted = extract_requirements(preprocess_description(description))
    classified = classify_requirements(extracted)

    result = detect_missing_information(description, extracted, classified)
    categories = {item["category"] for item in result["missing_information"]}

    assert result["original_text"] == description
    assert result["total_missing"] > 0
    assert "Payment requirements" in categories
    assert "Authentication" in categories
    assert "Data storage" in categories
    assert "Security" in categories
    for item in result["missing_information"]:
        assert item["suggested_question"].endswith("?")
        assert item["supporting_context"] == description


def test_missing_info_portfolio_website_skips_irrelevant_aspects() -> None:
    description = "Build a simple personal portfolio website to showcase my photography."
    extracted = extract_requirements(preprocess_description(description))
    classified = classify_requirements(extracted)

    result = detect_missing_information(description, extracted, classified)
    categories = {item["category"] for item in result["missing_information"]}

    assert "Payment requirements" not in categories
    assert "Authentication" not in categories
    assert "User roles and permissions" not in categories
    assert "Deployment" in categories
    assert "Maintenance" in categories


def test_missing_info_skips_already_specified_details() -> None:
    description = (
        "Build an e-commerce store using Stripe for credit card payments, "
        "OAuth login, RBAC permissions where admins can manage products, "
        "PostgreSQL database, HTTPS encryption, email notifications, "
        "hosted on AWS with ongoing monitoring and maintenance."
    )
    extracted = extract_requirements(preprocess_description(description))
    classified = classify_requirements(extracted)

    result = detect_missing_information(description, extracted, classified)
    categories = {item["category"] for item in result["missing_information"]}

    assert "Payment requirements" not in categories
    assert "Authentication" not in categories
    assert "User roles and permissions" not in categories
    assert "Data storage" not in categories
    assert "Security" not in categories
    assert "Notifications" not in categories
    assert "Deployment" not in categories
    assert "Maintenance" not in categories


def test_missing_info_empty_input() -> None:
    assert detect_missing_information("") == {
        "original_text": "",
        "missing_information": [],
        "total_missing": 0,
    }
    assert detect_missing_information("   \n\t  ") == {
        "original_text": "   \n\t  ",
        "missing_information": [],
        "total_missing": 0,
    }
    assert detect_missing_information(None) == {
        "original_text": "",
        "missing_information": [],
        "total_missing": 0,
    }


def test_missing_info_no_duplicates() -> None:
    description = (
        "Build an e-commerce store and online shop to sell products. "
        "Customers can add items to their cart and checkout."
    )
    result = detect_missing_information(description)
    categories = [item["category"] for item in result["missing_information"]]

    assert len(categories) == len(set(categories))
    assert categories.count("Payment requirements") == 1


def test_missing_info_different_project_types() -> None:
    saas_desc = "Create a SaaS analytics dashboard for concurrent team users with third-party API sync."
    portfolio_desc = "Create a static personal portfolio website."

    saas_categories = {
        item["category"]
        for item in detect_missing_information(saas_desc)["missing_information"]
    }
    portfolio_categories = {
        item["category"]
        for item in detect_missing_information(portfolio_desc)["missing_information"]
    }

    assert "Integrations" in saas_categories
    assert "Performance" in saas_categories
    assert "Integrations" not in portfolio_categories
    assert "Performance" not in portfolio_categories


def test_missing_info_suggested_questions_generated() -> None:
    description = "Create a web application where users can upload and manage files."
    result = detect_missing_information(description)

    assert result["total_missing"] > 0
    for item in result["missing_information"]:
        assert item["item"]
        assert item["reason"]
        assert item["suggested_question"].strip().endswith("?")
