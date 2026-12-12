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
from app.nlp.preprocessing import derive_project_title, preprocess_description
from app.validation.validator import validate_requirements

VAYUCHAIN_MIXED_CHAT_BRIEF = (
    "[10:14 AM, 12/11/2026] Karthik (Ops Head - VayuChain): Morning team! Sharing notes from our board call for the VayuChain Rx web dashboard + driver companion PWA.\n"
    "[10:15 AM, 12/11/2026] Karthik (Ops Head - VayuChain): Need a central dispatch portal where hub managers assign vaccine and diagnostic sample boxes to refrigerated vans across Hyderabad and Vijayawada.\n"
    "[10:17 AM, 12/11/2026] Dr. Meera (QA Lead): Every shipment box must enforce strict temperature bands (+2°C to +8°C for vaccines, -20°C for frozen biologics) and trigger an instant excursion alert if readings drift outside range for more than 5 minutes.\n"
    "[10:19 AM, 12/11/2026] Karthik (Ops Head - VayuChain): Also we want a drone-delivery dispatch tracker for remote clinics and an automated customer billing portal.\n"
    "[10:22 AM, 12/11/2026] Karthik (Ops Head - VayuChain): Actually scratch the drone-delivery tracker for Phase 1—DGCA approvals are stuck, so drop drones completely from v1.\n"
    "[10:25 AM, 12/11/2026] Ravi (Tech): For the driver PWA, skip offline storage and local caching completely—all our fleet drivers carry 5G phones so real-time sync is fine.\n"
    "[10:28 AM, 12/11/2026] Dr. Meera (QA Lead): Wait—hospital basement collection bays have zero cellular signal. Drivers must still be able to scan QR chain-of-custody seals and log box temperatures when there is no internet connection.\n"
    "[10:31 AM, 12/11/2026] Karthik (Ops Head - VayuChain): Good catch Meera. UI wise keep it clean with a dark-mode map view and high-contrast red/amber badges for temperature breaches.\n"
    "[10:34 AM, 12/11/2026] Ravi (Tech): Sensor integration depends on vendor onboarding: if Sensitech approves our sandbox API credentials by Wednesday, pull live BLE logger streams automatically; otherwise we will start with manual CSV sensor log uploads at hub drop-off.\n"
    "[10:36 AM, 12/11/2026] Karthik (Ops Head - VayuChain): Also clients need a downloadable PDF Certificate of Temperature Compliance after delivery. Let's get this moving ASAP!"
)


@pytest.fixture()
def api_client(tmp_path: Path):
    db_file = tmp_path / "test_vayuchain.db"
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
        signup = client.post(
            "/api/v1/auth/signup",
            json={
                "full_name": "BA Lead",
                "email": "balead@vayuchain.example",
                "password": "password123",
            },
        )
        client.headers.update({"Authorization": f"Bearer {signup.json()['access_token']}"})
        yield client

    app.dependency_overrides.clear()
    test_engine.dispose()


def test_contradiction_and_conditional_questions_prioritized() -> None:
    preprocessed = preprocess_description(VAYUCHAIN_MIXED_CHAT_BRIEF)
    extracted = extract_requirements(preprocessed)
    classified = classify_requirements(extracted)
    validated = validate_requirements(VAYUCHAIN_MIXED_CHAT_BRIEF, classified)
    missing = detect_missing_information(VAYUCHAIN_MIXED_CHAT_BRIEF, extracted, classified)
    result = generate_clarification_questions(classified, validated, missing)

    questions = result["questions"]
    assert len(questions) >= 3

    # Priority 1: Contradiction + conditional questions appear first with High priority
    q0 = questions[0]
    q1 = questions[1]
    assert q0["priority"] == "High"
    assert q0["related_category"] == "Conflicting requirements"
    assert "skip offline storage" in q0["question"].lower()
    assert "zero cellular signal" in q0["question"].lower()
    assert "Other" in (q0["options"] or [])

    assert q1["priority"] == "High"
    assert q1["related_category"] == "Conditional dependency"
    assert "sensitech" in q1["question"].lower()
    assert "manual csv" in q1["question"].lower()
    assert "Other" in (q1["options"] or [])


def test_mixed_chat_noise_stripping_and_mid_thread_retraction() -> None:
    title = derive_project_title(VAYUCHAIN_MIXED_CHAT_BRIEF)
    assert "10:14" not in title
    assert "karthik" not in title.lower()
    assert "morning team" not in title.lower()
    assert "vayuchain" in title.lower()

    preprocessed = preprocess_description(VAYUCHAIN_MIXED_CHAT_BRIEF)
    extracted = extract_requirements(preprocessed)
    classified = classify_requirements(extracted)
    validated = validate_requirements(VAYUCHAIN_MIXED_CHAT_BRIEF, classified)
    missing = detect_missing_information(VAYUCHAIN_MIXED_CHAT_BRIEF, extracted, classified)
    questions = generate_clarification_questions(classified, validated, missing)["questions"]

    stmts = [r["statement"].lower() for r in extracted["requirements"]]
    assert not any("drone" in s for s in stmts)
    assert not any("dgca" in s for s in stmts)
    assert not any("morning team" in s for s in stmts)
    assert not any("good catch" in s for s in stmts)
    assert not any("get this moving" in s for s in stmts)
    assert any("automated customer billing portal" in s for s in stmts)

    for q in questions:
        assert "drone" not in q["question"].lower()


def test_concrete_ui_cues_suppress_generic_visual_style_question() -> None:
    preprocessed = preprocess_description(VAYUCHAIN_MIXED_CHAT_BRIEF)
    extracted = extract_requirements(preprocessed)
    classified = classify_requirements(extracted)
    validated = validate_requirements(VAYUCHAIN_MIXED_CHAT_BRIEF, classified)
    missing = detect_missing_information(VAYUCHAIN_MIXED_CHAT_BRIEF, extracted, classified)
    questions = generate_clarification_questions(classified, validated, missing)["questions"]

    assert not any("visual style, color palette, or brand feel" in q["question"].lower() for q in questions)


def test_b2b_billing_skips_retail_checkout_and_multirole_skips_single_admin() -> None:
    b2b_brief = (
        "Build a dispatch portal where hub managers assign medical kits to drivers, "
        "QA leads audit cold-chain logs, and clients access an automated customer billing portal."
    )
    extracted = extract_requirements(preprocess_description(b2b_brief))
    classified = classify_requirements(extracted)
    validated = validate_requirements(b2b_brief, classified)
    missing = detect_missing_information(b2b_brief, extracted, classified)
    questions = generate_clarification_questions(classified, validated, missing)["questions"]

    all_opts = [opt.lower() for q in questions for opt in (q.get("options") or [])]
    all_qs = [q["question"].lower() for q in questions]

    assert "cash on delivery" not in all_opts
    assert "upi" not in all_opts
    assert "only one admin account" not in all_opts
    assert not any("update content, items, or prices yourself" in qt for qt in all_qs)
    assert any("automated invoices" in qt or "billing portal" in qt for qt in all_qs)
    assert any("hub managers" in qt and "drivers" in qt for qt in all_qs)


def test_no_ungrounded_expect_here_questions_and_end_to_end_api(api_client: TestClient) -> None:
    resp = api_client.post(
        "/api/v1/projects/analyze",
        json={"description": VAYUCHAIN_MIXED_CHAT_BRIEF},
    )
    assert resp.status_code == 200
    payload = resp.json()
    project_id = payload["project_id"]

    # Also verify persisted questions via GET /api/v1/projects/{project_id}/questions
    questions_resp = api_client.get(f"/api/v1/projects/{project_id}/questions")
    assert questions_resp.status_code == 200
    persisted_questions = questions_resp.json()

    questions = payload["clarification_questions"]
    assert len(questions) >= 4
    assert len(persisted_questions) == len(questions)

    req_stmts = [r["statement"].lower() for r in payload["extracted_requirements"]]
    assert not any("drone" in s for s in req_stmts)
    assert any("automated customer billing portal" in s for s in req_stmts)

    q_texts = [q["question_text"].lower() for q in persisted_questions]
    q_opts = [opt.lower() for q in persisted_questions for opt in (q.get("options") or [])]

    # 1 & 2. Contradiction + Sensitech conditional dependency questions persisted at High priority
    assert persisted_questions[0]["priority"] == "High"
    assert "skip offline storage" in q_texts[0]
    assert "zero cellular signal" in q_texts[0]
    assert persisted_questions[1]["priority"] == "High"
    assert "sensitech" in q_texts[1]
    assert "manual csv" in q_texts[1]

    # 3. Retracted drone feature omitted & dark-mode suppresses generic visual-style question
    assert not any("drone" in qt for qt in q_texts)
    assert not any("visual style, color palette, or brand feel" in qt for qt in q_texts)

    # 4. Retail checkout / price-CMS gated off; billing portal workflow & grounded prompts present
    assert "cash on delivery" not in q_opts
    assert "upi" not in q_opts
    assert not any("update content, items, or prices yourself" in qt for qt in q_texts)
    assert any("billing portal" in qt or "automated invoices" in qt for qt in q_texts)

    for q in persisted_questions:
        qt = q["question_text"].lower()
        assert "expect here?" not in qt
        assert "use this feature?" not in qt
        assert q["question_text"].endswith("?")

    # Vague standalone fallback still grounds itself in the requirement phrase
    vague_desc = "Dynamic custom escalation workflows somehow."
    ext = extract_requirements(preprocess_description(vague_desc))
    cls = classify_requirements(ext)
    val = validate_requirements(vague_desc, cls)
    qs = generate_clarification_questions(cls, val)["questions"]
    assert len(qs) >= 1
    for q in qs:
        assert "expect here?" not in q["question"].lower()
        assert "dynamic custom escalation" in q["question"].lower()


NIRMANFLOW_MIXED_CHAT_BRIEF = (
    "[09:10 AM, 12/12/2026] Ananya (PM): Good morning team! Sharing notes from our site review for NirmanFlow.\n"
    "[09:12 AM, 12/12/2026] Ananya (PM): Site engineers and subcontractors need a mobile-friendly web portal to log daily inspection photos and safety checklists.\n"
    "[09:15 AM, 12/12/2026] Vikram (Operations): For daily labour attendance at the main gate, skip RFID cards and NFC badges completely—use selfie facial-recognition check-in.\n"
    "[09:18 AM, 12/12/2026] Suresh (Safety Head): Fair point Ananya. Wait—with cement dust, welding glare; workers must check in with rugged UHF RFID wristbands instead of camera face scans.\n"
    "[09:20 AM, 12/12/2026] Priya (VP Ops): Agreed. Also give supervisors and subcontractors a billing portal for monthly progress claims. Let's get started ASAP!"
)


def test_nirmanflow_acknowledgment_stripping_conflict_and_domain_gating(api_client: TestClient) -> None:
    title = derive_project_title(NIRMANFLOW_MIXED_CHAT_BRIEF)
    assert "ananya" not in title.lower()
    assert "sharing notes" not in title.lower()
    assert "nirmanflow" in title.lower()

    resp = api_client.post(
        "/api/v1/projects/analyze",
        json={"description": NIRMANFLOW_MIXED_CHAT_BRIEF},
    )
    assert resp.status_code == 200
    payload = resp.json()
    project_id = payload["project_id"]

    questions_resp = api_client.get(f"/api/v1/projects/{project_id}/questions")
    assert questions_resp.status_code == 200
    questions = questions_resp.json()

    req_texts = [r["statement"].lower() for r in payload["extracted_requirements"]]
    assert not any("fair point" in r for r in req_texts)
    assert not any("sharing notes" in r for r in req_texts)
    assert not any("agreed" in r for r in req_texts)

    q_texts = [q["question_text"].lower() for q in questions]
    q_opts = [opt.lower() for q in questions for opt in (q.get("options") or [])]

    # 1. Priority 1 High contradiction on RFID vs facial-recognition, no fragmented Long text leaks
    assert questions[0]["priority"] == "High"
    assert "rfid" in q_texts[0]
    assert "facial-recognition" in q_texts[0] or "face scans" in q_texts[0]
    assert not any("fair point" in qt for qt in q_texts)
    assert not any("sharing notes" in qt for qt in q_texts)
    assert not any("cement dust, welding glare" in qt for qt in q_texts)
    assert not any(q["field_type"] == "Long text" and "rfid" in q["question_text"].lower() for q in questions)

    # 2. Zero academic "faculty members" or "student information" questions on labour attendance
    assert not any("faculty" in qt for qt in q_texts)
    assert not any("student information" in qt for qt in q_texts)

    # 3. Operational roles suppress single-admin fallback; non-retail suppresses content/price CMS
    assert "only one admin account" not in q_opts
    assert "no admin dashboard needed" not in q_opts
    assert not any("update content, items, or prices yourself" in qt for qt in q_texts)
    assert any("site engineers" in qt or "supervisors" in qt for qt in q_texts)


VOLTPULSE_MIXED_CHAT_BRIEF = (
    "[10:05 AM, 12/12/2026] Rohan (Fleet Lead): Sharing quick notes from our depot sync for VoltPulse—a web command center + driver mobile app for electric bus fleet charging.\n"
    "[10:07 AM, 12/12/2026] Rohan (Fleet Lead): Also add a peer-to-peer residential charger sharing marketplace for private EV owners and a vehicle-to-grid (V2G) peak power export tracker.\n"
    "[10:09 AM, 12/12/2026] Rohan (Fleet Lead): Actually scratch the peer-to-peer residential charger sharing marketplace—drop residential sharing completely from v1.\n"
    "[10:11 AM, 12/12/2026] Dev (Systems): For driver authentication at depot charger bays, skip physical RFID fleet cards completely—use license-plate OCR cameras.\n"
    "[10:14 AM, 12/12/2026] Meena (Depot Ops): Wait—with rain and mud at night depots, drivers must authenticate with physical ISO-14443 RFID fleet cards instead of license-plate OCR cameras.\n"
    "[10:16 AM, 12/12/2026] Dev (Systems): Telemetry depends on vendor onboarding: if ABB whitelists our OCPP 2.0.1 webhook keys by Thursday, stream live kilowatt meter readings directly; otherwise start with 15-minute CSV meter log imports from the depot gateway.\n"
)


def test_voltpulse_full_execution_report_cleanup_and_pending_dedup(api_client: TestClient) -> None:
    analyze_resp = api_client.post(
        "/api/v1/projects/analyze",
        json={"description": VOLTPULSE_MIXED_CHAT_BRIEF},
    )
    assert analyze_resp.status_code == 200
    analysis = analyze_resp.json()
    project_id = analysis["project_id"]

    # Approve all generated questions
    bulk_approve = api_client.patch(
        f"/api/v1/projects/{project_id}/questions/status",
        json={"status": "Approved"},
    )
    assert bulk_approve.status_code == 200

    # Generate form and shareable link
    assert api_client.post(f"/api/v1/projects/{project_id}/form").status_code == 201
    token = api_client.post(f"/api/v1/projects/{project_id}/form/link").json()["public_token"]
    form_questions = api_client.get(f"/api/v1/public/forms/{token}").json()["questions"]

    answers_payload: list[dict[str, object]] = []
    marked_one_pending = False
    for fq in form_questions:
        ql = fq["question_text"].lower()
        opts = fq.get("options") or []
        if "conflicting notes" in ql or "rfid" in ql:
            chosen = next((o for o in opts if "rfid" in o.lower()), opts[0])
            answers_payload.append(
                {
                    "question_id": fq["question_id"],
                    "answer": chosen,
                    "additional_details": "Use physical ISO-14443 RFID fleet cards for driver authentication at depot charger bays (replacing license-plate OCR cameras)",
                }
            )
        elif "abb" in ql or "ocpp" in ql or "lock as the v1 baseline" in ql:
            chosen = next((o for o in opts if "ship fallback in v1" in o.lower()), opts[0])
            answers_payload.append(
                {
                    "question_id": fq["question_id"],
                    "answer": chosen,
                    "additional_details": "Lock 15-minute CSV meter log imports from the depot gateway as the v1 baseline",
                }
            )
        elif not marked_one_pending and "Not sure yet" in opts:
            marked_one_pending = True
            answers_payload.append({"question_id": fq["question_id"], "answer": "Not sure yet"})
        elif fq["field_type"] == "Multiple choice" and opts:
            answers_payload.append({"question_id": fq["question_id"], "answer": [opts[0]]})
        elif fq["field_type"] == "Single choice" and opts:
            answers_payload.append({"question_id": fq["question_id"], "answer": opts[0]})
        elif fq["field_type"] == "Yes/No":
            answers_payload.append({"question_id": fq["question_id"], "answer": False})
        else:
            answers_payload.append({"question_id": fq["question_id"], "answer": "Confirmed for depot pilot"})

    submit_resp = api_client.post(
        f"/api/v1/public/forms/{token}/submit",
        json={"answers": answers_payload},
    )
    assert submit_resp.status_code == 201

    reanalyze_resp = api_client.post(f"/api/v1/projects/{project_id}/reanalyze")
    assert reanalyze_resp.status_code == 200

    report_resp = api_client.post(
        f"/api/v1/projects/{project_id}/report",
        json={"regenerate": True},
    )
    assert report_resp.status_code == 201
    report = report_resp.json()["report"]

    # 1. Meta-intro and peer-to-peer retraction omitted; V2G surviving branch kept
    overview_text = (report["project_overview"].get("summary") or "").lower()
    assert "sharing quick notes" not in overview_text
    assert "voltpulse" in overview_text

    features_text = " | ".join(f["feature"].lower() for f in report["features_to_implement"])
    roadmap_text = " | ".join(
        f"{t.get('title', '')} {t.get('description', '')}".lower()
        for t in report["development_tasks"]
    )
    infra_text = " | ".join(
        i.get("statement", "").lower()
        for i in report["technical_requirements"].get("infrastructure_and_deployment", [])
    )
    full_deliverable_text = f"{overview_text} {features_text} {roadmap_text} {infra_text}"

    assert "sharing quick notes" not in full_deliverable_text
    assert "peer-to-peer" not in full_deliverable_text
    assert "vehicle-to-grid (v2g)" in features_text or "vehicle-to-grid (v2g)" in roadmap_text

    # 2. Resolved contradiction headline replaced (no "skip physical rfid fleet cards")
    assert "skip physical rfid fleet cards" not in full_deliverable_text
    assert "iso-14443 rfid fleet cards" in features_text or "iso-14443 rfid fleet cards" in roadmap_text

    # 3. Resolved conditional baseline consolidated; raw if/otherwise clauses removed
    assert "if abb whitelists" not in full_deliverable_text
    assert "otherwise start with 15-minute csv" not in full_deliverable_text
    assert "15-minute csv meter log imports" in features_text or "15-minute csv meter log imports" in roadmap_text

    # 4. Pending Client Decisions deduplicated and excludes resolved ABB OCPP conditional question
    pending_section = report["unresolved_decisions"]
    pending_unanswered = [q.get("question", "").strip().lower() for q in pending_section.get("unanswered_questions", [])]
    pending_missing = [m.get("suggested_question", "").strip().lower() for m in pending_section.get("missing_decisions", [])]
    all_pending = pending_unanswered + pending_missing
    assert len(all_pending) == len(set(all_pending))
    assert not any("abb" in p or "ocpp" in p for p in all_pending)
    assert not any("ship fallback in v1" in p for p in all_pending)


def test_aquagrid_nfc_vs_paper_qr_reversal_ignores_modifiers() -> None:
    from app.extraction.conflicts import _extract_polarity_parts, detect_contradictions

    sent_a = "For AquaGrid pump checks, skip rugged waterproof NFC tags completely—scan printed paper QR stickers."
    sent_b = "Field crews must use industrial NFC badges instead of paper QR tags."

    pol_a = _extract_polarity_parts(sent_a)
    pol_b = _extract_polarity_parts(sent_b)

    # Descriptive modifiers ("rugged", "waterproof", "industrial", "printed", "paper") are stripped from polarity token matching
    assert "rugged" not in pol_a["neg_tokens"]
    assert "waterproof" not in pol_a["neg_tokens"]
    assert "printed" not in pol_a["pos_tokens"]
    assert "industrial" not in pol_b["pos_tokens"]
    assert "paper" not in pol_b["neg_tokens"]
    assert "nfc" in pol_a["neg_tokens"] and "nfc" in pol_b["pos_tokens"]
    assert "qr" in pol_a["pos_tokens"] and "qr" in pol_b["neg_tokens"]

    contradictions = detect_contradictions([sent_a, sent_b])
    assert len(contradictions) == 1
    conflict = contradictions[0]
    assert conflict["priority"] == "High"
    assert "nfc" in conflict["question"].lower()
    assert "qr" in conflict["question"].lower()
    assert "Other" in (conflict["options"] or [])

    # Full missing-info + question generation promotes it to Priority 1 High
    brief = f"{sent_a}\n{sent_b}"
    extracted = extract_requirements(preprocess_description(brief))
    classified = classify_requirements(extracted)
    validated = validate_requirements(brief, classified)
    missing = detect_missing_information(brief, extracted, classified)
    questions = generate_clarification_questions(classified, validated, missing)["questions"]

    assert questions[0]["priority"] == "High"
    assert questions[0]["related_category"] == "Conflicting requirements"
    assert "nfc" in questions[0]["question"].lower()
    assert "qr" in questions[0]["question"].lower()



