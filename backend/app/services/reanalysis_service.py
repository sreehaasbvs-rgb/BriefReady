import json
import re
from typing import Any

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.classification.classifier import classify_requirements
from app.database.repository import get_project_analysis_data
from app.extraction.missing_info import detect_missing_information
from app.forms.response_service import get_project_form_responses
from app.generation.question_generator import generate_clarification_questions
from app.models.project import ClarificationQuestion, ReanalysisResult
from app.nlp.localization import localize_requirement_statement, normalize_lang_code
from app.nlp.multilingual import normalize_regional_sentence
from app.nlp.reply_analysis import analyze_client_reply
from app.schemas.project import PostClarificationReanalysisResponse

_UNCLEAR_ANSWER_PATTERN = re.compile(
    r"^(?:not sure|not sure yet|unsure|tbd|to be decided|idk|don't know|do not know|maybe|later|n/a|none|unknown)\.?$",
    re.IGNORECASE,
)

_STOP_WORDS = {
    "the", "a", "an", "to", "for", "of", "and", "or", "in", "on", "is", "are",
    "be", "should", "must", "can", "will", "would", "want", "need", "able",
    "you", "your", "our", "my", "this", "that", "it", "with", "do", "does",
    "have", "has", "how", "what", "which", "who", "could", "like", "via",
}


def _is_substantive_answer(answer: str) -> bool:
    """Return True if a client answer provides actionable clarification."""
    cleaned = answer.strip()
    if not cleaned:
        return False
    return not bool(_UNCLEAR_ANSWER_PATTERN.match(cleaned))


def _content_tokens(text: str) -> set[str]:
    return {
        t
        for t in re.findall(r"[a-z0-9]+", text.lower())
        if t not in _STOP_WORDS and len(t) > 2
    }


def interpret_answer_in_context(
    question_text: str,
    answer: str,
    original_description: str = "",
) -> tuple[str, str, bool]:
    """Interpret a client's answer in the context of its clarification question.

    Returns (actionable_statement, category, is_excluded).
    """
    q_lower = question_text.strip().lower()
    raw_ans = answer.strip()
    norm_info = normalize_regional_sentence(raw_ans)
    effective_ans = (
        norm_info["normalized_sentence"]
        if norm_info.get("is_translated") and not norm_info.get("is_uncertain")
        else raw_ans
    )
    ans_clean = re.sub(r"^other:\s*", "", effective_ans, flags=re.IGNORECASE).strip()
    ans_lower = ans_clean.lower()

    # Handle explicit Yes / No answers in question context
    if ans_lower in {"no", "no."}:
        if any(k in q_lower for k in ("sensitive", "personal, health, or financial", "privacy")):
            return (
                "Out of scope (client confirmed not required): sensitive personal or financial data compliance",
                "Constraint",
                True,
            )
        if any(k in q_lower for k in ("domain", "hosting", "server")):
            return (
                "Provision domain registration and web hosting setup",
                "Infrastructure",
                False,
            )
        topic = question_text.strip().rstrip("?")
        return f"Out of scope (client confirmed not required): {topic}", "Constraint", True

    if ans_lower in {"yes", "yes."}:
        if any(k in q_lower for k in ("sensitive", "personal, health, or financial", "privacy")):
            return (
                "Enforce data protection, encryption, and privacy safeguards for sensitive data",
                "Non-functional",
                False,
            )
        if any(k in q_lower for k in ("admin dashboard", "update", "prices", "menu", "content")):
            return (
                "Provide an admin dashboard for self-service content and catalog updates",
                "Functional",
                False,
            )
        topic = question_text.strip().rstrip("?")
        return f"Support {topic}", "Functional", False

    # 1. Infrastructure / Domain / Hosting (checked BEFORE generic 'account' keyword)
    if any(k in q_lower for k in ("domain", "hosting", "server", "deploy")):
        if "already set up" in ans_lower or "we already have" in ans_lower:
            return (
                f"Use client's existing domain and hosting setup ({ans_clean})",
                "Infrastructure",
                False,
            )
        if "need help" in ans_lower or "set them up" in ans_lower:
            return (
                f"Provision domain registration and web hosting setup ({ans_clean})",
                "Infrastructure",
                False,
            )
        return f"Deployment and hosting configuration: {ans_clean}", "Infrastructure", False

    # 2. Timeline, budget, MVP scope
    if any(k in q_lower for k in ("timeframe", "launch", "budget", "mvp", "core features first")):
        return f"Launch timeline and scope priority: {ans_clean}", "Constraint", False

    # 3. Visual style, colors, branding, UI/UX
    if any(k in q_lower for k in ("visual style", "color", "palette", "brand", "look", "design")):
        return f"Apply visual design direction: {ans_clean}", "UI/UX", False

    # 4. Content / menu / catalog management
    if any(k in q_lower for k in ("admin dashboard", "update items", "update the content", "after launch")):
        if "admin" in ans_lower or "myself" in ans_lower:
            return (
                f"Provide an admin dashboard for self-service updates ({ans_clean})",
                "Functional",
                False,
            )
        return f"Post-launch content management workflow: {ans_clean}", "Functional", False

    # 5. Order fulfillment / delivery / pickup
    if any(k in q_lower for k in ("receive their orders", "fulfillment", "pickup", "delivery")):
        return f"Support order fulfillment options: {ans_clean}", "Functional", False

    # 6. Order / booking flow
    if any(k in q_lower for k in ("complete orders", "online payment", "submit a request")):
        return f"Implement customer ordering workflow: {ans_clean}", "Functional", False

    # 7. Payments
    if any(k in q_lower for k in ("pay", "payment")):
        return f"Support customer payments via {ans_clean}", "Functional", False

    # 8. User access / authentication (only when NOT domain/hosting)
    if any(k in q_lower for k in ("access the website", "who should be able to access", "sign in", "login")):
        return f"Configure user access model: {ans_clean}", "Functional", False

    # 9. Roles and permissions
    if any(k in q_lower for k in ("access levels", "team members", "admins", "roles", "permissions")):
        return f"Implement role and permission levels: {ans_clean}", "Functional", False

    # 10. Notifications
    if any(k in q_lower for k in ("receive updates", "notified", "notifications")):
        return f"Send customer notifications via {ans_clean}", "Functional", False

    # 11. External integrations
    if any(k in q_lower for k in ("connected to", "tools or services", "integrat")):
        return f"Integrate external service(s): {ans_clean}", "Technical", False

    # 12. Data storage / uploads
    if any(k in q_lower for k in ("save or upload", "files", "storage")):
        return f"Support saving and storing: {ans_clean}", "Technical", False

    # 13. Traffic / performance
    if any(k in q_lower for k in ("speed", "simultaneous usage", "at the same time", "traffic")):
        return f"Target performance and capacity: {ans_clean}", "Non-functional", False

    # Fallback: classify using full context
    classified = classify_requirements(
        {
            "original_text": original_description,
            "requirements": [
                {
                    "id": "CTX-001",
                    "statement": ans_clean,
                    "source_sentence": ans_clean,
                    "context": question_text,
                }
            ],
        }
    )["classified_requirements"]
    category = classified[0]["category"] if classified else "Unclear"
    if category == "Unclear":
        category = "Functional"
    return ans_clean, category, False


def _serialize_reanalysis(record: ReanalysisResult) -> PostClarificationReanalysisResponse:
    """Convert a persisted ReanalysisResult ORM object to its Pydantic response."""
    return PostClarificationReanalysisResponse(
        reanalysis_id=record.id,
        project_id=record.project_id,
        reanalysis_status=record.reanalysis_status,
        updated_requirements=json.loads(record.updated_requirements_json),
        newly_confirmed_requirements=json.loads(record.newly_confirmed_requirements_json),
        resolved_missing_information=json.loads(record.resolved_missing_information_json),
        remaining_missing_information=json.loads(record.remaining_missing_information_json),
        updated_clarification_questions=json.loads(
            record.updated_clarification_questions_json
        ),
        client_response_references=json.loads(record.client_response_references_json),
        ai_recommendations=json.loads(record.ai_recommendations_json),
        created_at=record.created_at,
    )


def run_post_clarification_reanalysis(
    db: Session,
    project_id: int,
) -> PostClarificationReanalysisResponse:
    """Reanalyse a project using its initial analysis and submitted client responses."""
    analysis_data = get_project_analysis_data(db, project_id)
    if analysis_data is None:
        raise LookupError(f"Project with ID {project_id} was not found.")

    project = analysis_data["project"]
    initial_requirements = analysis_data["requirements"]
    initial_missing = analysis_data["missing_information"]
    initial_questions: list[ClarificationQuestion] = analysis_data[
        "clarification_questions"
    ]

    form, responses = get_project_form_responses(db, project_id)
    if not responses:
        raise ValueError(
            f"Project {project_id} has no submitted client responses to reanalyze."
        )

    # Load previous reanalysis (if any) so multiple rounds preserve prior confirmations
    prior_record = db.scalars(
        select(ReanalysisResult)
        .where(ReanalysisResult.project_id == project_id)
        .order_by(ReanalysisResult.id.desc())
    ).first()
    prior_clarifications_by_req_id: dict[int, str] = {}
    prior_status_by_req_id: dict[int, tuple[str, str]] = {}
    prior_newly_confirmed: list[dict[str, Any]] = []
    if prior_record is not None:
        for prev_req in json.loads(prior_record.updated_requirements_json):
            if prev_req.get("client_clarification"):
                prior_clarifications_by_req_id[prev_req["id"]] = prev_req["client_clarification"]
            if prev_req.get("validation_status") in {"Confirmed", "Supported"}:
                prior_status_by_req_id[prev_req["id"]] = (
                    prev_req["validation_status"],
                    prev_req.get("category", "Functional"),
                )
        prior_newly_confirmed = json.loads(prior_record.newly_confirmed_requirements_json)

    cq_by_id = {cq.id: cq for cq in initial_questions}
    req_tokens_by_id = {
        req.id: _content_tokens(req.requirement_text) for req in initial_requirements
    }
    existing_req_texts = [req.requirement_text for req in initial_requirements]
    all_raw_answers = [r.answer for r in responses]

    response_refs: list[dict[str, Any]] = []
    responses_by_req_id: dict[int, list[dict[str, Any]]] = {}
    substantive_answers: list[dict[str, Any]] = []
    unresolved_answer_questions: list[dict[str, Any]] = []

    answered_form_qids: set[int] = set()
    for resp in responses:
        form_q = resp.question
        answered_form_qids.add(form_q.id)
        orig_cq = cq_by_id.get(form_q.clarification_question_id)
        rel_req_id = orig_cq.related_requirement_id if orig_cq else None

        reply_info = analyze_client_reply(
            question_text=form_q.question_text,
            raw_answer=resp.answer,
            original_description=project.original_description,
            existing_requirements=existing_req_texts,
            prior_answers=[a for a in all_raw_answers if a != resp.answer],
        )
        reply_type = reply_info["reply_type"]

        # If not explicitly linked, check if this question+answer semantically elaborates an existing requirement
        if rel_req_id is None and reply_info["is_substantive"]:
            qa_tokens = _content_tokens(f"{form_q.question_text} {resp.answer}")
            best_req_id = None
            best_score = 0.0
            for r_id, r_tokens in req_tokens_by_id.items():
                if not r_tokens or not qa_tokens:
                    continue
                overlap = len(r_tokens & qa_tokens) / len(r_tokens)
                if overlap >= 0.5 and overlap > best_score:
                    best_score = overlap
                    best_req_id = r_id
            rel_req_id = best_req_id

        ref = {
            "response_id": resp.id,
            "form_question_id": form_q.id,
            "clarification_question_id": form_q.clarification_question_id,
            "related_requirement_id": rel_req_id,
            "question_text": form_q.question_text,
            "answer": resp.answer,
            "submitted_at": resp.submitted_at.isoformat(),
            "reply_classification": reply_info,
        }
        response_refs.append(ref)

        if rel_req_id is not None:
            responses_by_req_id.setdefault(rel_req_id, []).append(ref)

        if reply_type == "confirmed":
            substantive_answers.append(ref)
        elif reply_type == "partial_approval":
            approved_ref = dict(ref)
            approved_ref["answer"] = reply_info.get("approved_part") or resp.answer
            substantive_answers.append(approved_ref)
            unresolved_answer_questions.append(
                {
                    "id": f"REQ-PARTIAL-{form_q.id}",
                    "statement": f"{form_q.question_text} (follow up on remaining/excluded scope: {reply_info.get('excluded_part') or resp.answer})",
                    "category": "Unclear",
                    "source_sentence": form_q.question_text,
                    "status": "Needs Review",
                    "explanation": reply_info["explanation"],
                    "reply_type": reply_type,
                }
            )
        else:
            unresolved_answer_questions.append(
                {
                    "id": f"REQ-UNRES-{form_q.id}",
                    "statement": f"{form_q.question_text} ({reply_type.replace('_', ' ')}: '{resp.answer}')",
                    "category": "Unclear",
                    "source_sentence": form_q.question_text,
                    "status": "Needs Review",
                    "explanation": reply_info["explanation"],
                    "reply_type": reply_type,
                }
            )

    # Check for any form questions that remained unanswered
    for form_q in form.form_questions:
        if form_q.id not in answered_form_qids:
            unresolved_answer_questions.append(
                {
                    "id": f"REQ-UNANS-{form_q.id}",
                    "statement": form_q.question_text,
                    "category": "Unclear",
                    "source_sentence": form_q.question_text,
                    "status": "Needs Review",
                    "explanation": "Question was not answered by the client.",
                }
            )

    # 1. Update requirements while preserving original evidence and prior clarifications
    updated_requirements: list[dict[str, Any]] = []
    for req in initial_requirements:
        linked_refs = responses_by_req_id.get(req.id, [])
        confirmed_linked = [
            r
            for r in linked_refs
            if (r.get("reply_classification") or {}).get("reply_type") == "confirmed"
        ]
        partial_linked = [
            r
            for r in linked_refs
            if (r.get("reply_classification") or {}).get("reply_type") == "partial_approval"
        ]
        substantive_linked = confirmed_linked or partial_linked

        updated_category = req.category
        updated_status = req.validation_status
        clarification_note: str | None = prior_clarifications_by_req_id.get(req.id)

        if req.id in prior_status_by_req_id:
            updated_status, updated_category = prior_status_by_req_id[req.id]

        if confirmed_linked:
            first_ref = confirmed_linked[0]
            interpreted_stmt, interpreted_cat, _ = interpret_answer_in_context(
                first_ref["question_text"],
                first_ref["answer"],
                original_description=project.original_description,
            )
            if updated_category == "Unclear" and interpreted_cat != "Unclear":
                updated_category = interpreted_cat
            elif updated_category in {"Functional", "Non-functional"} and interpreted_cat in {"UI/UX", "Infrastructure", "Constraint"}:
                if req.category == "Unclear":
                    updated_category = interpreted_cat
            updated_status = "Confirmed"
            clarification_note = "; ".join(
                dict.fromkeys(r["answer"].strip() for r in confirmed_linked if r["answer"].strip())
            )
        elif partial_linked:
            updated_status = "Needs Review"
            clarification_note = "; ".join(
                dict.fromkeys(r["answer"].strip() for r in partial_linked if r["answer"].strip())
            )
        elif linked_refs and req.id not in prior_status_by_req_id:
            updated_status = "Needs Review"
            clarification_note = linked_refs[0]["answer"]

        updated_requirements.append(
            {
                "id": req.id,
                "requirement_text": req.requirement_text,
                "category": updated_category,
                "validation_status": updated_status,
                "supporting_evidence": req.supporting_evidence,
                "validation_reason": req.validation_reason,
                "source_language": getattr(req, "source_language", None),
                "normalized_text": getattr(req, "normalized_text", None),
                "client_clarification": clarification_note,
            }
        )

    # 2. Identify newly confirmed requirements from substantive client answers
    target_lang = normalize_lang_code(getattr(project, "output_language", "en"))
    newly_confirmed_requirements: list[dict[str, Any]] = []
    seen_confirmed_statements: set[str] = set()

    for idx, ref in enumerate(substantive_answers, start=1):
        actionable_stmt, category, is_excluded = interpret_answer_in_context(
            ref["question_text"],
            ref["answer"],
            original_description=project.original_description,
        )
        norm_stmt = actionable_stmt.strip().lower()
        if norm_stmt in seen_confirmed_statements:
            continue
        seen_confirmed_statements.add(norm_stmt)

        newly_confirmed_requirements.append(
            {
                "id": f"CONF-{idx:03d}",
                "statement": localize_requirement_statement(actionable_stmt, target_lang),
                "normalized_statement": actionable_stmt,
                "output_language": target_lang,
                "category": category,
                "status": "Confirmed by Client",
                "is_client_confirmed": True,
                "is_excluded": is_excluded,
                "related_requirement_id": ref["related_requirement_id"],
                "is_elaboration": ref["related_requirement_id"] is not None,
                "source_response_id": ref["response_id"],
                "supporting_evidence": f"Client answered '{ref['answer']}' to '{ref['question_text']}'",
            }
        )

    # Preserve non-duplicate confirmations from prior rounds
    for prev_conf in prior_newly_confirmed:
        prev_norm = str(prev_conf.get("statement") or "").strip().lower()
        if prev_norm and prev_norm not in seen_confirmed_statements:
            seen_confirmed_statements.add(prev_norm)
            newly_confirmed_requirements.append(prev_conf)

    # 3. Re-evaluate missing information with client answers
    combined_description = "\n".join(
        [project.original_description]
        + [f"{ref['question_text']} {ref['answer']}" for ref in substantive_answers]
    )
    re_detected_missing = detect_missing_information(combined_description)
    still_missing_categories = {
        m["category"] for m in re_detected_missing.get("missing_information") or []
    }

    resolved_missing: list[dict[str, Any]] = []
    remaining_missing: list[dict[str, Any]] = []

    for m in initial_missing:
        m_tokens = set(re.findall(r"[a-z0-9]+", m.suggested_question.lower()))
        matching_substantive = [
            ref
            for ref in substantive_answers
            if m.category.lower() in ref["question_text"].lower()
            or ref["question_text"].strip().lower() in m.suggested_question.lower()
            or (
                m_tokens
                and len(m_tokens & set(re.findall(r"[a-z0-9]+", ref["question_text"].lower())))
                / len(m_tokens)
                >= 0.55
            )
        ]
        if m.category not in still_missing_categories or matching_substantive:
            resolved_missing.append(
                {
                    "id": m.id,
                    "category": m.category,
                    "description": m.description,
                    "supporting_context": m.supporting_context,
                    "resolved_by_response_ids": [
                        r["response_id"] for r in matching_substantive
                    ],
                }
            )
        else:
            remaining_missing.append(
                {
                    "id": m.id,
                    "category": m.category,
                    "description": m.description,
                    "reason": m.reason,
                    "suggested_question": m.suggested_question,
                    "supporting_context": m.supporting_context,
                }
            )

    # 4. Generate additional clarification questions only for unresolved/remaining items
    follow_up_questions = generate_clarification_questions(
        validated={"validated_requirements": unresolved_answer_questions},
        missing_info={"missing_information": remaining_missing},
    )["questions"]

    # 5. Generate AI recommendations clearly separated from confirmed requirements
    ai_recommendations: list[dict[str, Any]] = []
    for rem in remaining_missing:
        ai_recommendations.append(
            {
                "type": "ai_recommendation",
                "is_client_confirmed": False,
                "category": rem["category"],
                "recommendation": (
                    f"Clarify '{rem['category']}' ({rem['description']}) before finalizing implementation estimates."
                ),
            }
        )
    if not ai_recommendations:
        ai_recommendations.append(
            {
                "type": "ai_recommendation",
                "is_client_confirmed": False,
                "category": "Planning",
                "recommendation": "All tracked clarification areas were addressed; review confirmed requirements with the client before development.",
            }
        )

    # 6. Persist reanalysis snapshot without overwriting historical records
    record = ReanalysisResult(
        project_id=project.id,
        form_id=form.id,
        reanalysis_status="completed",
        updated_requirements_json=json.dumps(updated_requirements),
        newly_confirmed_requirements_json=json.dumps(newly_confirmed_requirements),
        resolved_missing_information_json=json.dumps(resolved_missing),
        remaining_missing_information_json=json.dumps(remaining_missing),
        updated_clarification_questions_json=json.dumps(follow_up_questions),
        client_response_references_json=json.dumps(response_refs),
        ai_recommendations_json=json.dumps(ai_recommendations),
    )

    try:
        db.add(record)
        db.commit()
        db.refresh(record)
    except SQLAlchemyError as exc:
        db.rollback()
        raise RuntimeError("Failed to persist post-clarification reanalysis.") from exc

    return _serialize_reanalysis(record)


def get_latest_reanalysis(
    db: Session,
    project_id: int,
) -> PostClarificationReanalysisResponse:
    """Retrieve the latest post-clarification reanalysis result for a project."""
    analysis_data = get_project_analysis_data(db, project_id)
    if analysis_data is None:
        raise LookupError(f"Project with ID {project_id} was not found.")

    stmt = (
        select(ReanalysisResult)
        .where(ReanalysisResult.project_id == project_id)
        .order_by(ReanalysisResult.id.desc())
    )
    record = db.scalars(stmt).first()
    if record is None:
        raise LookupError(f"No reanalysis found for project {project_id}.")

    return _serialize_reanalysis(record)
