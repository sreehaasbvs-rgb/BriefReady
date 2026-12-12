from app.classification.classifier import classify_requirements
from app.extraction.extractor import extract_requirements
from app.extraction.missing_info import detect_missing_information
from app.generation.question_generator import generate_clarification_questions
from app.nlp.preprocessing import preprocess_description
from app.validation.validator import validate_requirements


def _run_pipeline(description: str) -> tuple[dict, dict]:
    preprocessed = preprocess_description(description)
    extracted = extract_requirements(preprocessed)
    classified = classify_requirements(extracted)
    validated = validate_requirements(description, classified)
    missing = detect_missing_information(description, extracted, classified)
    questions = generate_clarification_questions(classified, validated, missing)
    return missing, questions


def test_telugu_normalized_brief_suppresses_payment_and_user_access_boilerplate() -> None:
    brief = (
        "మాకు Android మరియు iOS మొబైల్ యాప్ కావాలి. "
        "కస్టమర్ లాగిన్ ఓటీపీ తో ఉండాలి, మరియు అడ్మిన్ డ్యాష్‌బోర్డ్ ఉండాలి. "
        "ఆర్డర్లకు పేమెంట్ కోసం యూపీఐ, డెబిట్ కార్డ్ మరియు క్యాష్ ఆన్ డెలివరీ ఉండాలి."
    )
    missing, questions = _run_pipeline(brief)
    missing_cats = {item["category"] for item in missing["missing_information"]}
    q_texts = [q["question"].lower() for q in questions["questions"]]

    assert "Payment requirements" not in missing_cats
    assert "Authentication" not in missing_cats
    assert "Deployment" not in missing_cats
    assert not any("submit a request without online payment" in q for q in q_texts)
    assert not any("who should be able to access the website" in q for q in q_texts)
    assert not any("website domain or hosting account" in q for q in q_texts)


def test_tenglish_mixed_order_brief_with_cod_suppresses_online_vs_offline_payment_question() -> None:
    brief = (
        "Customers order cheyali quickly. "
        "Payment kosam UPI or COD undali. "
        "Phone login with OTP and admin dashboard kavali."
    )
    missing, questions = _run_pipeline(brief)
    missing_cats = {item["category"] for item in missing["missing_information"]}
    q_texts = [q["question"].lower() for q in questions["questions"]]

    assert "Payment requirements" not in missing_cats
    assert "Authentication" not in missing_cats
    assert not any("submit a request without online payment" in q for q in q_texts)


def test_mobile_only_app_suppresses_website_domain_hosting_but_hybrid_web_keeps_it() -> None:
    mobile_only = "Build an Android and iOS mobile app for local grocery delivery."
    mobile_missing, mobile_qs = _run_pipeline(mobile_only)
    mobile_cats = {item["category"] for item in mobile_missing["missing_information"]}
    assert "Deployment" not in mobile_cats
    assert not any("domain or hosting" in q["question"].lower() for q in mobile_qs["questions"])

    hybrid_web = "Build an Android mobile app and a customer website for grocery shopping."
    hybrid_missing, _ = _run_pipeline(hybrid_web)
    hybrid_cats = {item["category"] for item in hybrid_missing["missing_information"]}
    assert "Deployment" in hybrid_cats


def test_user_access_suppressed_only_when_both_customer_auth_and_admin_stated() -> None:
    both_stated = (
        "Build an e-commerce store with customer login via OTP and an admin dashboard."
    )
    both_missing, _ = _run_pipeline(both_stated)
    assert "Authentication" not in {
        item["category"] for item in both_missing["missing_information"]
    }

    only_customer = "Build an e-commerce store with OTP login for shoppers."
    only_cust_missing, _ = _run_pipeline(only_customer)
    assert "Authentication" in {
        item["category"] for item in only_cust_missing["missing_information"]
    }


def test_fast_delivery_gap_trigger_and_suppression() -> None:
    without_sla = "Build an Android mobile app with fast delivery for groceries."
    missing_no_sla, qs_no_sla = _run_pipeline(without_sla)
    cats_no_sla = {item["category"] for item in missing_no_sla["missing_information"]}
    assert "Delivery SLA" in cats_no_sla
    assert any(
        "delivery time window" in q["question"].lower() and "delivery radius" in q["question"].lower()
        for q in qs_no_sla["questions"]
    )
    # Fast delivery must not trigger website platform speed/simultaneous-usage boilerplate
    assert not any("simultaneous usage" in q["question"].lower() for q in qs_no_sla["questions"])

    with_sla = "Build an Android mobile app with express delivery within 30 minutes across city zones."
    missing_with_sla, _ = _run_pipeline(with_sla)
    assert "Delivery SLA" not in {
        item["category"] for item in missing_with_sla["missing_information"]
    }


def test_coupon_discount_gap_trigger_and_suppression() -> None:
    without_rules = "Build an online grocery store with coupon and discount support."
    missing_no_rules, qs_no_rules = _run_pipeline(without_rules)
    assert "Promotions and discounts" in {
        item["category"] for item in missing_no_rules["missing_information"]
    }
    assert any("discount rules" in q["question"].lower() for q in qs_no_rules["questions"])

    with_rules = (
        "Build an online grocery store supporting percentage discount coupons "
        "with a minimum order value and expiry date."
    )
    missing_with_rules, _ = _run_pipeline(with_rules)
    assert "Promotions and discounts" not in {
        item["category"] for item in missing_with_rules["missing_information"]
    }


def test_legacy_data_migration_gap_trigger_and_suppression() -> None:
    without_format = "Build a store management app and import old stock from our existing inventory."
    missing_no_fmt, qs_no_fmt = _run_pipeline(without_format)
    assert "Data migration" in {
        item["category"] for item in missing_no_fmt["missing_information"]
    }
    assert any("existing inventory or legacy data" in q["question"].lower() for q in qs_no_fmt["questions"])

    with_format = "Build a store management app and migrate data from Excel and Tally."
    missing_with_fmt, _ = _run_pipeline(with_format)
    assert "Data migration" not in {
        item["category"] for item in missing_with_fmt["missing_information"]
    }


def test_question_generation_is_deterministic_across_repeated_runs() -> None:
    brief = (
        "మాకు Android మొబైల్ యాప్ కావాలి. ఫాస్ట్ డెలివరీ మరియు కూపన్ ఆప్షన్ ఉండాలి. "
        "పాత స్టాక్ ఇంపోర్ట్ చేయాలి."
    )
    first_missing, first_qs = _run_pipeline(brief)
    second_missing, second_qs = _run_pipeline(brief)

    assert first_missing == second_missing
    assert first_qs == second_qs
