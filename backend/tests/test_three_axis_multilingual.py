from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

from app.database.session import create_db_engine, get_db, init_db
from app.main import app


@pytest.fixture()
def client(tmp_path: Path):
    """Provide a FastAPI TestClient backed by an isolated temporary SQLite database."""
    db_file = tmp_path / "test_three_axis_multilingual.db"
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
        yield test_client

    app.dependency_overrides.clear()
    test_engine.dispose()


def _signup_user(client: TestClient, email: str, preferred_language: str = "en") -> dict[str, str]:
    resp = client.post(
        "/api/v1/auth/signup",
        json={
            "full_name": "Multilingual Freelancer",
            "email": email,
            "password": "password123",
            "preferred_language": preferred_language,
        },
    )
    assert resp.status_code == 201
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


def test_telugu_input_to_telugu_output_and_original_evidence_preserved(client: TestClient) -> None:
    headers = _signup_user(client, "te_to_te@example.com", preferred_language="te")
    resp = client.post(
        "/api/v1/projects/analyze",
        json={
            "project_name": "Cafe Telugu",
            "description": "వెబ్‌సైట్ లో లాగిన్ ఉండాలి.",
            "input_language": "auto",
            "output_language": "te",
        },
        headers=headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["output_language"] == "te"
    project_id = data["project_id"]

    proj_data = client.get(f"/api/v1/projects/{project_id}", headers=headers).json()
    reqs = proj_data["requirements"]
    assert len(reqs) >= 1
    assert reqs[0]["supporting_evidence"] == "వెబ్‌సైట్ లో లాగిన్ ఉండాలి."
    assert reqs[0]["source_language"] == "te"
    assert "login" in (reqs[0]["normalized_text"] or "").lower()
    assert any("\u0c00" <= ch <= "\u0c7f" for ch in reqs[0]["requirement_text"])


def test_telugu_and_hindi_input_to_english_output_independently_of_interface_language(
    client: TestClient,
) -> None:
    # Freelancer uses UI in Telugu, but requests English output for developer handoff
    headers = _signup_user(client, "te_ui_en_out@example.com", preferred_language="te")
    mixed_chat = (
        "వెబ్‌సైట్ లో లాగిన్ ఉండాలి.\n"
        "मेनू दिखाना है\n"
        "Payment option tarvatha add cheddam.\n"
        "Chat feature nahi chahiye."
    )
    resp = client.post(
        "/api/v1/projects/analyze",
        json={
            "project_name": "Multi-Lang Brief",
            "description": mixed_chat,
            "input_language": "auto",
            "output_language": "en",
        },
        headers=headers,
    )
    assert resp.status_code == 200
    project_id = resp.json()["project_id"]

    proj_data = client.get(f"/api/v1/projects/{project_id}", headers=headers).json()
    reqs = proj_data["requirements"]
    statements = " ".join(r["requirement_text"].lower() for r in reqs)
    evidences = " ".join(r["supporting_evidence"] for r in reqs)

    # Output is English semantic meaning, while original evidence stays verbatim
    assert "login" in statements
    assert "menu" in statements
    assert "deferred" in statements
    assert "must not include chat feature" in statements
    assert "వెబ్‌సైట్ లో లాగిన్ ఉండాలి." in evidences
    assert "मेनू दिखाना है" in evidences
    assert "Payment option tarvatha add cheddam." in evidences


def test_english_input_to_telugu_output_and_report_localization(client: TestClient) -> None:
    # Freelancer uses UI in English, client writes English, output requested in Telugu
    headers = _signup_user(client, "en_to_te@example.com", preferred_language="en")
    resp = client.post(
        "/api/v1/projects/analyze",
        json={
            "project_name": "English to Telugu Cafe",
            "description": "The website must support login. Users must be able to view menu.",
            "input_language": "en",
            "output_language": "te",
        },
        headers=headers,
    )
    assert resp.status_code == 200
    project_id = resp.json()["project_id"]

    proj_data = client.get(f"/api/v1/projects/{project_id}", headers=headers).json()
    reqs = proj_data["requirements"]
    assert any("\u0c00" <= ch <= "\u0c7f" for ch in reqs[0]["requirement_text"])
    assert reqs[0]["supporting_evidence"] == "The website must support login."

    rep_resp = client.post(
        f"/api/v1/projects/{project_id}/report",
        json={"project_name": "English to Telugu Cafe", "output_language": "te"},
        headers=headers,
    )
    assert rep_resp.status_code == 201
    report = rep_resp.json()["report"]
    all_out = " ".join(
        [r["statement"] for r in report["functional_requirements"]]
        + [t["title"] for t in report["development_tasks"]]
        + [d["deliverable"] for d in report["deliverables"]]
    )
    assert any("\u0c00" <= ch <= "\u0c7f" for ch in all_out)


def test_multilingual_clarification_form_reanalysis_and_interface_switch_isolation(
    client: TestClient,
) -> None:
    headers = _signup_user(client, "form_flow@example.com", preferred_language="en")
    analyze_resp = client.post(
        "/api/v1/projects/analyze",
        json={
            "project_name": "Storefront",
            "description": "Build an online store to sell handmade gifts. Users must register with email.",
            "input_language": "auto",
            "output_language": "en",
        },
        headers=headers,
    )
    assert analyze_resp.status_code == 200
    project_id = analyze_resp.json()["project_id"]

    # Reuse the generated payment question (converted to Short text so free-text Hinglish can be submitted)
    # and reject the rest, avoiding duplicate-question 400 validation errors.
    existing_qs = client.get(f"/api/v1/projects/{project_id}/questions", headers=headers).json()
    payment_q = next(
        (q for q in existing_qs if "pay" in q["question_text"].lower()),
        None,
    )
    for q in existing_qs:
        if payment_q and q["id"] == payment_q["id"]:
            continue
        client.patch(
            f"/api/v1/projects/{project_id}/questions/{q['id']}/status",
            json={"status": "Rejected"},
            headers=headers,
        )

    if payment_q is not None:
        qid = payment_q["id"]
        edit_resp = client.patch(
            f"/api/v1/projects/{project_id}/questions/{qid}",
            json={
                "question_text": payment_q["question_text"],
                "field_type": "Short text",
                "options": None,
                "priority": "High",
            },
            headers=headers,
        )
        assert edit_resp.status_code == 200
    else:
        q_add = client.post(
            f"/api/v1/projects/{project_id}/questions",
            json={
                "question_text": "How would you like customers to pay for their orders?",
                "reason": "Clarify payment",
                "field_type": "Short text",
                "priority": "High",
            },
            headers=headers,
        )
        assert q_add.status_code == 201
        qid = q_add.json()["id"]

    client.patch(
        f"/api/v1/projects/{project_id}/questions/{qid}/status",
        json={"status": "Approved"},
        headers=headers,
    )

    client.post(f"/api/v1/projects/{project_id}/form", headers=headers)
    token = client.post(f"/api/v1/projects/{project_id}/form/link", headers=headers).json()["public_token"]

    # Client opens shared form in Hindi (?lang=hi) -> question is localized to Hindi
    public_hi = client.get(f"/api/v1/public/forms/{token}?lang=hi")
    assert public_hi.status_code == 200
    q_hi_text = public_hi.json()["questions"][0]["question_text"]
    assert any("\u0900" <= ch <= "\u097f" for ch in q_hi_text)

    # Client submits a Hinglish deferred reply -> preserved verbatim & flagged deferred in reanalysis
    submit_resp = client.post(
        f"/api/v1/public/forms/{token}/submit",
        json={
            "answers": [
                {
                    "question_id": public_hi.json()["questions"][0]["question_id"],
                    "answer": "Payment gateway baad mein add karenge.",
                }
            ]
        },
    )
    assert submit_resp.status_code == 201

    re_resp = client.post(f"/api/v1/projects/{project_id}/reanalyze", headers=headers)
    assert re_resp.status_code == 200
    re_data = re_resp.json()
    assert re_data["client_response_references"][0]["answer"] == "Payment gateway baad mein add karenge."
    assert re_data["client_response_references"][0]["reply_classification"]["reply_type"] == "deferred"

    # Switching user interface language to Tamil does NOT alter stored project data
    client.patch("/api/v1/auth/me", json={"preferred_language": "ta"}, headers=headers)
    after_switch = client.get(f"/api/v1/projects/{project_id}", headers=headers).json()
    assert after_switch["project"]["original_description"] == (
        "Build an online store to sell handmade gifts. Users must register with email."
    )
    assert after_switch["project"]["output_language"] == "en"


def test_telugu_report_full_sentences_no_word_mixing_and_structural_parity_with_english(
    client: TestClient,
) -> None:
    headers = _signup_user(client, "parity_te@example.com", preferred_language="te")
    brief = (
        "Build an e-commerce store to sell handmade jewelry online. "
        "Users must register with email. "
        "The platform must maintain 99.9% uptime."
    )
    analyze_resp = client.post(
        "/api/v1/projects/analyze",
        json={
            "project_name": "Parity Store",
            "description": brief,
            "input_language": "en",
            "output_language": "en",
        },
        headers=headers,
    )
    assert analyze_resp.status_code == 200
    project_id = analyze_resp.json()["project_id"]

    # Generate English report first
    en_resp = client.post(
        f"/api/v1/projects/{project_id}/report",
        json={"project_name": "Parity Store", "output_language": "en"},
        headers=headers,
    )
    assert en_resp.status_code == 201
    en_report = en_resp.json()["report"]

    # Regenerate same project report in Telugu
    te_resp = client.post(
        f"/api/v1/projects/{project_id}/report",
        json={"project_name": "Parity Store", "regenerate": True, "output_language": "te"},
        headers=headers,
    )
    assert te_resp.status_code == 201
    te_report = te_resp.json()["report"]

    # 1. Structural parity between English and Telugu reports
    assert len(te_report["functional_requirements"]) == len(en_report["functional_requirements"])
    assert len(te_report["deliverables"]) == len(en_report["deliverables"])
    assert [t["task_id"] for t in te_report["development_tasks"]] == [
        t["task_id"] for t in en_report["development_tasks"]
    ]
    assert [t["dependencies"] for t in te_report["development_tasks"]] == [
        t["dependencies"] for t in en_report["development_tasks"]
    ]
    assert len(te_report["unresolved_decisions"]["missing_decisions"]) == len(
        en_report["unresolved_decisions"]["missing_decisions"]
    )

    # 2. No unconfirmed Admin deliverable introduced
    en_delivs = " ".join(d["deliverable"].lower() for d in en_report["deliverables"])
    te_delivs = " ".join(d["deliverable"] for d in te_report["deliverables"])
    assert "admin" not in en_delivs
    assert "అడ్మిన్" not in te_delivs

    # 3. Full Telugu sentences without broken English-Telugu inline word mixing
    te_statements = " ".join(r["statement"] for r in te_report["functional_requirements"])
    assert "with ఇమెయిల్" not in te_statements
    assert "నోటిఫికేషన్లు via" not in te_statements
    assert any("\u0c00" <= ch <= "\u0c7f" for ch in te_statements)

    # 4. Original English evidence preserved verbatim
    evidences = " ".join(r["evidence"] for r in te_report["functional_requirements"])
    assert "Users must register with email." in evidences


def test_automatic_output_language_switching_preserves_version_and_persists_across_reads(
    client: TestClient,
) -> None:
    headers = _signup_user(client, "autoswitch@example.com", preferred_language="te")
    brief = (
        "Build an e-commerce store to sell handmade jewelry online. "
        "Users must register with email. "
        "The platform must maintain 99.9% uptime. Make it modern and nice."
    )
    analyze_resp = client.post(
        "/api/v1/projects/analyze",
        json={
            "project_name": "Handmade Jewelry Store",
            "description": brief,
            "input_language": "en",
            "output_language": "en",
        },
        headers=headers,
    )
    assert analyze_resp.status_code == 200
    project_id = analyze_resp.json()["project_id"]

    # Generate initial English report -> version 1
    gen_resp = client.post(
        f"/api/v1/projects/{project_id}/report",
        json={"project_name": "Handmade Jewelry Store", "output_language": "en"},
        headers=headers,
    )
    assert gen_resp.status_code == 201
    assert gen_resp.json()["version"] == 1
    en_report = gen_resp.json()["report"]

    # Switch to Telugu via GET ?lang=te -> NO Regenerate needed, version stays 1
    te_get = client.get(f"/api/v1/projects/{project_id}/report?lang=te", headers=headers)
    assert te_get.status_code == 200
    assert te_get.json()["version"] == 1
    assert te_get.json()["output_language"] == "te"
    te_report = te_get.json()["report"]

    # Overview, UI/UX, functional, deliverables, roadmap, pending decisions are localized in Telugu
    assert any("\u0c00" <= ch <= "\u0c7f" for ch in te_report["project_overview"]["summary"])
    assert "Build an e-commerce store" not in te_report["project_overview"]["summary"]
    assert all(
        any("\u0c00" <= ch <= "\u0c7f" for ch in d["deliverable"])
        for d in te_report["deliverables"]
    )
    assert all(
        any("\u0c00" <= ch <= "\u0c7f" for ch in t["title"])
        for t in te_report["development_tasks"]
    )

    # Refresh simulation: subsequent GET without ?lang returns persisted Telugu report
    refresh_get = client.get(f"/api/v1/projects/{project_id}/report", headers=headers)
    assert refresh_get.status_code == 200
    assert refresh_get.json()["output_language"] == "te"
    assert refresh_get.json()["version"] == 1

    # Switch back to English via GET ?lang=en -> identical to original English report, version still 1
    en_get = client.get(f"/api/v1/projects/{project_id}/report?lang=en", headers=headers)
    assert en_get.status_code == 200
    assert en_get.json()["version"] == 1
    assert en_get.json()["output_language"] == "en"
    assert en_get.json()["report"]["functional_requirements"] == en_report["functional_requirements"]
    assert en_get.json()["report"]["deliverables"] == en_report["deliverables"]


def test_canonical_telugu_translations_for_access_roles_storage_ui_and_pending_questions() -> None:
    from app.nlp.localization import localize_question_text, localize_requirement_statement

    samples = [
        "Configure user access model: Both customers and administrators.",
        "Implement role and permission levels: Multiple staff or admin roles.",
        "Support saving and storing: Customer profiles, Order or booking history.",
        "Make it modern and nice.",
        "Match my existing brand or logo.",
    ]
    for s in samples:
        out = localize_requirement_statement(s, "te")
        assert any("\u0c00" <= ch <= "\u0c7f" for ch in out), f"Expected Telugu for: {s}"

    q_te = localize_question_text(
        "Would you like to update content, items, or prices yourself through an admin dashboard?",
        "te",
    )
    assert any("\u0c00" <= ch <= "\u0c7f" for ch in q_te)


@pytest.mark.parametrize(
    ("lang", "lo", "hi"),
    [
        ("te", "\u0c00", "\u0c7f"),
        ("hi", "\u0900", "\u097f"),
        ("ta", "\u0b80", "\u0bff"),
        ("ur", "\u0600", "\u06ff"),
    ],
)
def test_switching_output_language_updates_report_for_te_hi_ta_ur_without_version_bump(
    client: TestClient,
    lang: str,
    lo: str,
    hi: str,
) -> None:
    headers = _signup_user(client, f"switch_{lang}@example.com", preferred_language="en")
    brief = "Build an e-commerce store to sell handmade jewelry online. Users must register with email."
    analyze_resp = client.post(
        "/api/v1/projects/analyze",
        json={
            "project_name": "Jewelry Store",
            "description": brief,
            "input_language": "en",
            "output_language": "en",
        },
        headers=headers,
    )
    assert analyze_resp.status_code == 200
    project_id = analyze_resp.json()["project_id"]

    gen_resp = client.post(
        f"/api/v1/projects/{project_id}/report",
        json={"project_name": "Jewelry Store", "output_language": "en"},
        headers=headers,
    )
    assert gen_resp.status_code == 201
    assert gen_resp.json()["version"] == 1

    switched = client.get(f"/api/v1/projects/{project_id}/report?lang={lang}", headers=headers)
    assert switched.status_code == 200
    body = switched.json()
    assert body["version"] == 1
    assert body["output_language"] == lang
    rep = body["report"]
    combined = " ".join(
        [rep["project_overview"]["summary"]]
        + [r["statement"] for r in rep["functional_requirements"]]
        + [d["deliverable"] for d in rep["deliverables"]]
        + [t["title"] for t in rep["development_tasks"]]
    )
    assert any(lo <= ch <= hi for ch in combined)
    assert rep["functional_requirements"][0]["evidence"]


def test_frontend_report_section_headings_localized_for_te_hi_ta_ur() -> None:
    translations_js = (
        Path(__file__).resolve().parents[2] / "frontend" / "src" / "i18n" / "translations.js"
    ).read_text(encoding="utf-8")
    app_translations_js = (
        Path(__file__).resolve().parents[2] / "frontend" / "src" / "i18n" / "appTranslations.js"
    ).read_text(encoding="utf-8")

    # Section headings 1-7 exist for te, hi, ta, ur across translations.js / appTranslations.js
    combined_i18n = translations_js + "\n" + app_translations_js
    for key in (
        "report.s1",
        "report.s2",
        "report.s3",
        "report.s4",
        "report.s5",
        "report.s6",
        "report.s7",
        "report.confirmedTech",
        "report.integrations",
        "report.performance",
        "report.security",
        "report.infrastructure",
        "report.constraints",
        "report.advisory",
        "report.item",
        "report.items",
        "report.show",
        "report.hide",
    ):
        assert combined_i18n.count(f"'{key}'") >= 5, f"Missing translations for {key} across all 5 languages"



