import json
import re
from typing import Any

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.classification.classifier import classify_requirements
from app.database.repository import get_project_analysis_data
from app.extraction.missing_info import detect_missing_information
from app.forms.response_service import get_project_form_responses, split_answer_clauses
from app.generation.question_generator import generate_clarification_questions, infer_question_priority
from app.models.project import ClarificationQuestion, ReanalysisResult
from app.nlp.reply_analysis import analyze_client_reply
from app.nlp.localization import localize_requirement_statement, normalize_lang_code
from app.nlp.multilingual import normalize_regional_sentence
from app.nlp.reply_analysis import analyze_client_reply
from app.schemas.project import PostClarificationReanalysisResponse

_STOP_WORDS = {
    "the", "a", "an", "to", "for", "of", "and", "or", "in", "on", "is", "are",
    "be", "should", "must", "can", "will", "would", "want", "need", "able",
    "you", "your", "our", "my", "this", "that", "it", "with", "do", "does",
    "have", "has", "how", "what", "which", "who", "could", "like", "via",
}


def _is_substantive_answer(answer: str) -> bool:
    """Return True if a client answer contains at least one non-conditional clarification clause."""
    return bool(split_answer_clauses(answer)["has_substantive"])


def _extract_topic_from_yes_no_question(question_text: str) -> str:
    topic = question_text.strip().rstrip("?").strip()
    topic = re.sub(
        r"^(?:do\s+you\s+(?:need|want)(?:\s+to)?|will\s+(?:the\s+platform|you|users?)(?:\s+need\s+to)?|"
        r"should\s+(?:the\s+platform|customers?|users?)|would\s+you\s+like(?:\s+to)?|"
        r"are\s+there\s+any|does\s+(?:the\s+system|it)|can\s+(?:users?|customers?))\s+",
        "",
        topic,
        flags=re.IGNORECASE,
    ).strip()
    return topic or question_text.strip().rstrip("?")


def _is_yes_no_answer(answer: str) -> bool:
    cleaned = re.sub(r"^other:\s*", "", (answer or "").strip(), flags=re.IGNORECASE)
    return bool(re.match(r"^(?:yes|no)\b(?:\s*\(Details:\s*.+\))?\.?$", cleaned, re.IGNORECASE))


def _content_tokens(text: str) -> set[str]:
    return {
        t
        for t in re.findall(r"[a-z0-9]+", text.lower())
        if t not in _STOP_WORDS and len(t) > 2
    }


_DETAILS_RE = re.compile(r"^(.*?)\s*\(Details:\s*(.+)\)\s*$", re.IGNORECASE)


def _format_resolved_contradiction_statement(question_text: str, ans_clean: str) -> str:
    """Turn a resolved contradiction option (+ optional Details note) into a clean affirmative headline."""
    q_lower = question_text.lower()
    m_det = _DETAILS_RE.match(ans_clean.strip())
    if m_det:
        opt_main = re.sub(r"\s*\([^)]*\)$", "", m_det.group(1).strip()).strip()
        det = m_det.group(2).strip().rstrip(".")
        opt_tokens = _content_tokens(opt_main)
        det_tokens = _content_tokens(det)
        if det and (len(det) >= 28 or (opt_tokens and len(opt_tokens & det_tokens) >= 2)):
            return det[0].upper() + det[1:] if det[0].islower() else det
        if opt_main and det:
            return f"{opt_main} ({det})"

    if "on offline support" in q_lower and ans_clean.lower().startswith("yes"):
        return "Support offline queuing and sync"
    cleaned = ans_clean.strip().rstrip(".")
    return cleaned[0].upper() + cleaned[1:] if cleaned and cleaned[0].islower() else cleaned


def _format_resolved_conditional_statement(question_text: str, ans_clean: str) -> str:
    """Consolidate a resolved conditional dependency choice (+ Details note) into a confirmed v1 statement."""
    m_det = _DETAILS_RE.match(ans_clean.strip())
    main_opt = m_det.group(1).strip() if m_det else ans_clean.strip()
    det = m_det.group(2).strip().rstrip(".") if m_det else ""
    phase2_suffix = (
        " (with live integration toggle deferred to Phase 2)"
        if "phase 2" in main_opt.lower()
        else ""
    )

    if det:
        body = re.sub(r"^lock\s+", "", det, flags=re.IGNORECASE).strip().rstrip(".")
        if body and not re.match(
            r"^(?:use|import|stream|start|support|provide|enable|build|implement)\b",
            body,
            re.IGNORECASE,
        ):
            body = f"Use {body[0].lower() + body[1:] if body[0].isupper() and not body.startswith(('CSV', 'API', 'OCPP', 'BLE', 'V2G', 'RFID')) else body}"
        elif body and body[0].islower():
            body = body[0].upper() + body[1:]
        if phase2_suffix and "phase 2" not in body.lower():
            return f"{body}{phase2_suffix}"
        return body

    m_fb = re.search(r"fallback\s+'([^']+)'", question_text, re.IGNORECASE)
    if m_fb and "fallback" in main_opt.lower():
        fb = re.sub(r"^(?:we\s+will\s+|otherwise\s+|start\s+with\s+)", "", m_fb.group(1).strip(), flags=re.IGNORECASE).strip()
        fb_clean = f"Use {fb} as the v1 baseline"
        return f"{fb_clean}{phase2_suffix}"
    return main_opt


def _is_contradiction_question(q_text: str) -> bool:
    q_l = q_text.lower()
    return any(
        k in q_l
        for k in ("conflicting notes", "conflicting rules", "which behavior should apply", "which approach should v1 use")
    )


def _is_conditional_question(q_text: str) -> bool:
    q_l = q_text.lower()
    return any(
        k in q_l
        for k in ("which path should we lock as the v1 baseline", "lock as the v1 baseline", "wait for this dependency")
    )


def _quote_overlaps_requirement(quote: str, req_text: str, evidence_text: str) -> bool:
    q_clean = re.sub(r"\.\.\.$", "", quote.strip().lower()).strip(" .,;:!?")
    if not q_clean:
        return False
    req_l = req_text.lower()
    evid_l = evidence_text.lower()
    if len(q_clean) >= 12 and (q_clean in req_l or q_clean in evid_l):
        return True
    q_tokens = _content_tokens(q_clean)
    if not q_tokens:
        return False
    req_tokens = _content_tokens(req_l)
    evid_tokens = _content_tokens(evid_l)
    if len(q_tokens & req_tokens) >= min(3, len(q_tokens)):
        return True
    if evid_tokens and len(q_tokens) >= 3 and len(q_tokens & evid_tokens) / len(q_tokens) >= 0.7:
        return True
    return False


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

    # Handle explicit Yes / No answers (with or without '(Details: ...)') in question context
    yn_match = re.match(
        r"^(yes|no)\b(?:\s*\(Details:\s*(.+)\))?\.?$",
        ans_clean,
        re.IGNORECASE,
    )
    if yn_match:
        yn_val = yn_match.group(1).lower()
        yn_details = (yn_match.group(2) or "").strip()
        details_suffix = f" (Details: {yn_details})" if yn_details else ""

        if yn_val == "no":
            if any(k in q_lower for k in ("sensitive", "personal, health, or financial", "personal or financial", "privacy")):
                return (
                    f"Out of scope (client confirmed not required): sensitive personal or financial data compliance{details_suffix}",
                    "Constraint",
                    True,
                )
            if any(k in q_lower for k in ("domain", "hosting", "server")):
                return (
                    f"Provision domain registration and web hosting setup{details_suffix}",
                    "Infrastructure",
                    False,
                )
            topic = _extract_topic_from_yes_no_question(question_text)
            return f"Out of scope (client confirmed not required): {topic}{details_suffix}", "Constraint", True

        # yn_val == "yes"
        if any(k in q_lower for k in ("sensitive", "personal, health, or financial", "personal or financial", "privacy")):
            if yn_details:
                return (
                    f"Handle sensitive personal and financial information (Details: {yn_details})",
                    "Non-functional",
                    False,
                )
            return (
                "Handle sensitive personal and financial information with encryption and privacy safeguards",
                "Non-functional",
                False,
            )
        if any(k in q_lower for k in ("admin dashboard", "update", "prices", "menu", "content")):
            return (
                f"Provide an admin dashboard for self-service content and catalog updates{details_suffix}",
                "Functional",
                False,
            )
        if any(k in q_lower for k in ("domain", "hosting", "server")):
            return (
                f"Provision domain registration and web hosting setup{details_suffix}",
                "Infrastructure",
                False,
            )
        if any(k in q_lower for k in ("visual style", "color", "palette", "brand", "look", "design")):
            dir_text = yn_details if yn_details else "confirmed by client"
            return (
                f"Apply visual design direction: {dir_text}",
                "UI/UX",
                False,
            )
        topic = _extract_topic_from_yes_no_question(question_text)
        if topic.lower().startswith("handle "):
            core_stmt = topic[0].upper() + topic[1:]
        else:
            core_stmt = f"Support {topic}"
        return f"{core_stmt}{details_suffix}", "Functional", False

    ans_lower = ans_clean.lower()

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
    if (
        any(k in q_lower for k in ("visual style", "color", "palette", "brand", "look", "design", "layout", "theme", "aesthetic"))
        or re.search(r"\b(?:ui|ux|ui/ux)\b", q_lower)
    ):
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

    # 12b. Contradiction resolution
    if _is_contradiction_question(question_text):
        resolved_stmt = _format_resolved_contradiction_statement(question_text, ans_clean)
        classified = classify_requirements(
            {
                "original_text": original_description,
                "requirements": [
                    {
                        "id": "CTX-CONFLICT",
                        "statement": resolved_stmt,
                        "source_sentence": resolved_stmt,
                        "context": question_text,
                    }
                ],
            }
        )["classified_requirements"]
        category = classified[0]["category"] if classified else "Functional"
        if category == "Unclear":
            category = "Functional"
        return resolved_stmt, category, False

    # 12c. Conditional baseline resolution
    if _is_conditional_question(question_text):
        resolved_stmt = _format_resolved_conditional_statement(question_text, ans_clean)
        return resolved_stmt, "Functional", False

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
    req_by_id = {req.id: req for req in initial_requirements}
    req_tokens_by_id = {
        req.id: _content_tokens(req.requirement_text) for req in initial_requirements
    }
    existing_req_texts = [req.requirement_text for req in initial_requirements]
    all_raw_answers = [r.answer for r in responses]
    rejected_question_texts = {
        q.question_text.strip().lower()
        for q in initial_questions
        if (q.status or "").strip().lower() == "rejected"
    }
    rejected_question_tokens = [
        _content_tokens(q.question_text)
        for q in initial_questions
        if (q.status or "").strip().lower() == "rejected"
    ]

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

        parsed_answer = split_answer_clauses(resp.answer)
        substantive_answer_text = parsed_answer["substantive_answer"]
        conditional_clauses = parsed_answer["conditional_clauses"]
        has_substantive = parsed_answer["has_substantive"]

        # Analyze full answer or substantive segment with reply_analysis (evasive/deferred/contradictory/partial)
        reply_probe_text = (
            substantive_answer_text
            if has_substantive and conditional_clauses
            else resp.answer
        )
        reply_info = analyze_client_reply(
            question_text=form_q.question_text,
            raw_answer=reply_probe_text,
            original_description=project.original_description,
            existing_requirements=existing_req_texts,
            prior_answers=[a for a in all_raw_answers if a != resp.answer],
        )
        reply_type = reply_info["reply_type"]

        if has_substantive and not conditional_clauses and reply_type in {
            "contradictory",
            "conditional_approval",
            "deferred",
            "evasive",
            "vague",
        }:
            has_substantive = False
            substantive_answer_text = ""
        elif reply_type == "partial_approval" and reply_info.get("approved_part"):
            substantive_answer_text = reply_info["approved_part"]
            has_substantive = True

        interpreted_stmt = ""
        interpreted_cat = "Functional"
        interpreted_excluded = False
        if has_substantive:
            interpreted_stmt, interpreted_cat, interpreted_excluded = interpret_answer_in_context(
                form_q.question_text,
                substantive_answer_text,
                original_description=project.original_description,
            )

        # If not explicitly linked, check if this question+answer semantically elaborates an existing requirement
        if rel_req_id is None and has_substantive and reply_info["is_substantive"]:
            qa_tokens = _content_tokens(f"{form_q.question_text} {substantive_answer_text}")
            best_req_id = None
            best_score = 0.0
            for r_id, r_tokens in req_tokens_by_id.items():
                if not r_tokens or not qa_tokens:
                    continue
                # Never attach UI/UX questions onto non-UI Infrastructure/Technical/Constraint requirements
                req_obj = req_by_id.get(r_id)
                if (
                    interpreted_cat == "UI/UX"
                    and req_obj is not None
                    and req_obj.category not in {"Unclear", "UI/UX"}
                ):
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
            "substantive_answer": substantive_answer_text,
            "conditional_clauses": conditional_clauses,
            "has_conditional": bool(conditional_clauses),
            "submitted_at": resp.submitted_at.isoformat(),
            "reply_classification": reply_info,
        }
        response_refs.append(ref)

        if rel_req_id is not None:
            responses_by_req_id.setdefault(rel_req_id, []).append(ref)

        if has_substantive and reply_type == "confirmed":
            substantive_answers.append(ref)
        elif reply_type == "partial_approval":
            approved_ref = dict(ref)
            approved_ref["answer"] = reply_info.get("approved_part") or resp.answer
            approved_ref["substantive_answer"] = approved_ref["answer"]
            substantive_answers.append(approved_ref)
            partial_q = f"{form_q.question_text} (follow up on remaining/excluded scope: {reply_info.get('excluded_part') or resp.answer})"
            unresolved_answer_questions.append(
                {
                    "id": f"REQ-PARTIAL-{form_q.id}",
                    "statement": partial_q,
                    "direct_followup_question": partial_q,
                    "category": "Unclear",
                    "source_sentence": form_q.question_text,
                    "status": "Needs Review",
                    "explanation": reply_info["explanation"],
                    "reply_type": reply_type,
                }
            )
        elif has_substantive:
            substantive_answers.append(ref)

        if conditional_clauses or (not has_substantive and reply_type != "partial_approval"):
            if conditional_clauses:
                pending_clauses = conditional_clauses
                for c_idx, cond_clause in enumerate(pending_clauses, start=1):
                    cond_clean = cond_clause.strip()
                    is_bare_unclear = bool(
                        re.match(
                            r"^(?:not\s+sure(?:\s+yet)?|unsure|tbd|idk|don'?t\s+know|maybe|later|n/a|none|unknown)\.?$",
                            cond_clean,
                            re.IGNORECASE,
                        )
                    )
                    if is_bare_unclear:
                        pending_q = form_q.question_text
                        explanation = (
                            f"Client response '{cond_clean}' did not resolve the question."
                        )
                    else:
                        pending_q = f"{form_q.question_text} (Pending client confirmation: {cond_clean})"
                        explanation = (
                            f"Client clause '{cond_clean}' is conditional or tentative and requires final confirmation."
                        )
                    unresolved_answer_questions.append(
                        {
                            "id": f"REQ-UNRES-{form_q.id}-{c_idx}",
                            "statement": form_q.question_text,
                            "direct_followup_question": pending_q,
                            "conditional_clause": cond_clean,
                            "category": "Unclear",
                            "source_sentence": form_q.question_text,
                            "status": "Needs Review",
                            "explanation": explanation,
                            "reply_type": reply_type,
                        }
                    )
            else:
                unres_stmt = f"{form_q.question_text} ({reply_type.replace('_', ' ')}: '{resp.answer}')"
                unresolved_answer_questions.append(
                    {
                        "id": f"REQ-UNRES-{form_q.id}",
                        "statement": unres_stmt,
                        "direct_followup_question": unres_stmt,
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
                    "direct_followup_question": form_q.question_text,
                    "category": "Unclear",
                    "source_sentence": form_q.question_text,
                    "status": "Needs Review",
                    "explanation": "Question was not answered by the client.",
                }
            )

    # Collect resolved contradiction & conditional source quotes so negated/raw conditional clauses get rewritten cleanly or superseded
    resolved_conflict_quotes: list[str] = []
    resolved_conditional_quotes: list[str] = []
    for ref in substantive_answers:
        if ref.get("has_conditional"):
            continue
        q_txt = str(ref.get("question_text") or "")
        quotes = [q.strip() for q in re.findall(r"'([^']{6,})'", q_txt) if q.strip()]
        if _is_contradiction_question(q_txt):
            resolved_conflict_quotes.extend(quotes)
        elif _is_conditional_question(q_txt):
            resolved_conditional_quotes.extend(quotes)

    # 1. Update requirements while preserving original evidence and prior clarifications
    updated_requirements: list[dict[str, Any]] = []
    absorbed_conflict_indices: set[int] = set()
    absorbed_conditional_indices: set[int] = set()

    for req in initial_requirements:
        linked_refs = responses_by_req_id.get(req.id, [])
        confirmed_linked = [
            r
            for r in linked_refs
            if r.get("substantive_answer")
            and (r.get("reply_classification") or {}).get("reply_type", "confirmed") == "confirmed"
        ]
        partial_linked = [
            r
            for r in linked_refs
            if (r.get("reply_classification") or {}).get("reply_type") == "partial_approval"
        ]

        updated_req_text = req.requirement_text
        updated_norm_text = getattr(req, "normalized_text", None)
        updated_category = req.category
        updated_status = req.validation_status
        clarification_note: str | None = prior_clarifications_by_req_id.get(req.id)

        if req.id in prior_status_by_req_id:
            updated_status, updated_category = prior_status_by_req_id[req.id]

        is_linked_conflict = bool(
            confirmed_linked
            and (
                _is_contradiction_question(confirmed_linked[0]["question_text"])
                or "conflicts" in (req.validation_reason or "").lower()
            )
        )
        is_linked_conditional = bool(
            confirmed_linked and _is_conditional_question(confirmed_linked[0]["question_text"])
        )

        if confirmed_linked:
            first_ref = confirmed_linked[0]
            first_subst = str(first_ref.get("substantive_answer") or first_ref["answer"])
            interpreted_stmt, interpreted_cat, _ = interpret_answer_in_context(
                first_ref["question_text"],
                first_subst,
                original_description=project.original_description,
            )
            if is_linked_conflict or is_linked_conditional:
                # Replace rejected/conditional statement headline cleanly rather than appending to "skip ..." / "otherwise ..."
                updated_req_text = interpreted_stmt
                updated_norm_text = interpreted_stmt
                updated_category = interpreted_cat if interpreted_cat != "Unclear" else "Functional"
                updated_status = "Confirmed"
                clarification_note = None
                if is_linked_conflict:
                    absorbed_conflict_indices.add(req.id)
                if is_linked_conditional:
                    absorbed_conditional_indices.add(req.id)
            else:
                # Keep UI/UX confirmations cleanly separated if this requirement is non-UI (e.g. Infrastructure)
                ui_mismatch = interpreted_cat == "UI/UX" and req.category not in {"Unclear", "UI/UX"}
                if not ui_mismatch:
                    if updated_category == "Unclear" and interpreted_cat != "Unclear":
                        updated_category = interpreted_cat
                    elif updated_category in {"Functional", "Non-functional"} and interpreted_cat in {"UI/UX", "Infrastructure", "Constraint"}:
                        if req.category == "Unclear":
                            updated_category = interpreted_cat
                    updated_status = "Confirmed"
                    formatted_notes: list[str] = []
                    for r in confirmed_linked:
                        s_ans = str(r.get("substantive_answer") or "").strip()
                        if not s_ans:
                            continue
                        if _is_yes_no_answer(s_ans):
                            sem_stmt, _, _ = interpret_answer_in_context(
                                r["question_text"],
                                s_ans,
                                original_description=project.original_description,
                            )
                            formatted_notes.append(sem_stmt)
                        else:
                            formatted_notes.append(s_ans)
                    if formatted_notes:
                        clarification_note = "; ".join(dict.fromkeys(formatted_notes))
        elif partial_linked:
            updated_status = "Needs Review"
            clarification_note = "; ".join(
                dict.fromkeys(r["answer"].strip() for r in partial_linked if r["answer"].strip())
            )
        elif linked_refs and req.id not in prior_status_by_req_id:
            updated_status = "Needs Review"
            clarification_note = linked_refs[0]["answer"]

        # Supersede unlinked or sibling opposing/raw conditional fragments once resolved by client decision
        if (
            updated_status != "Superseded"
            and req.id not in absorbed_conflict_indices
            and req.id not in absorbed_conditional_indices
        ):
            evid_txt = req.supporting_evidence or ""
            if resolved_conflict_quotes and any(
                _quote_overlaps_requirement(q, req.requirement_text, evid_txt)
                for q in resolved_conflict_quotes
            ):
                updated_status = "Superseded"
                clarification_note = "Superseded by confirmed client resolution."
            elif resolved_conditional_quotes and any(
                _quote_overlaps_requirement(q, req.requirement_text, evid_txt)
                for q in resolved_conditional_quotes
            ):
                updated_status = "Superseded"
                clarification_note = "Superseded by confirmed v1 baseline selection."

        updated_requirements.append(
            {
                "id": req.id,
                "requirement_text": updated_req_text,
                "category": updated_category,
                "validation_status": updated_status,
                "supporting_evidence": req.supporting_evidence,
                "validation_reason": req.validation_reason,
                "source_language": getattr(req, "source_language", None),
                "normalized_text": updated_norm_text,
                "client_clarification": clarification_note,
            }
        )

    # 2. Identify newly confirmed requirements from substantive client answers
    target_lang = normalize_lang_code(getattr(project, "output_language", "en"))
    newly_confirmed_requirements: list[dict[str, Any]] = []
    seen_confirmed_statements: set[str] = set()

    for idx, ref in enumerate(substantive_answers, start=1):
        subst_ans = str(ref.get("substantive_answer") or "").strip()
        if not subst_ans:
            continue
        actionable_stmt, category, is_excluded = interpret_answer_in_context(
            ref["question_text"],
            subst_ans,
            original_description=project.original_description,
        )
        norm_stmt = actionable_stmt.strip().lower()
        if norm_stmt in seen_confirmed_statements:
            continue
        seen_confirmed_statements.add(norm_stmt)

        rel_id = ref["related_requirement_id"]
        rel_req = req_by_id.get(rel_id) if rel_id is not None else None
        is_ui_separated = (
            category == "UI/UX"
            and rel_req is not None
            and rel_req.category not in {"Unclear", "UI/UX"}
        )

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
                "related_requirement_id": None if is_ui_separated else rel_id,
                "is_elaboration": rel_id is not None and not is_ui_separated,
                "source_response_id": ref["response_id"],
                "supporting_evidence": f"Client answered '{subst_ans}' to '{ref['question_text']}'",
            }
        )

    # Preserve non-duplicate confirmations from prior rounds
    for prev_conf in prior_newly_confirmed:
        prev_norm = str(prev_conf.get("statement") or "").strip().lower()
        if prev_norm and prev_norm not in seen_confirmed_statements:
            seen_confirmed_statements.add(prev_norm)
            newly_confirmed_requirements.append(prev_conf)

    # 3. Re-evaluate missing information with client answers (substantive clauses only)
    combined_description = "\n".join(
        [project.original_description]
        + [
            f"{ref['question_text']} {ref['substantive_answer']}"
            for ref in substantive_answers
            if ref.get("substantive_answer")
        ]
    )
    re_detected_missing = detect_missing_information(combined_description)
    still_missing_categories = {
        m["category"] for m in re_detected_missing.get("missing_information") or []
    }

    resolved_missing: list[dict[str, Any]] = []
    remaining_missing: list[dict[str, Any]] = []

    def _is_rejected_question_text(text: str) -> bool:
        norm = text.strip().lower()
        if not norm:
            return False
        if norm in rejected_question_texts:
            return True
        tokens = _content_tokens(norm)
        if tokens:
            for r_tok in rejected_question_tokens:
                if r_tok and len(tokens & r_tok) / max(len(tokens), len(r_tok)) >= 0.75:
                    return True
        return False

    for m in initial_missing:
        if _is_rejected_question_text(m.suggested_question):
            continue
        m_tokens = set(re.findall(r"[a-z0-9]+", m.suggested_question.lower()))
        matching_substantive = [
            ref
            for ref in substantive_answers
            if not ref.get("has_conditional")
            and (
                m.category.lower() in ref["question_text"].lower()
                or ref["question_text"].strip().lower() in m.suggested_question.lower()
                or (
                    m_tokens
                    and len(m_tokens & set(re.findall(r"[a-z0-9]+", ref["question_text"].lower())))
                    / len(m_tokens)
                    >= 0.55
                )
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

    # 4. Generate topic-specific follow-up questions for conditional/unresolved items and remaining gaps
    follow_up_questions: list[dict[str, Any]] = []
    seen_followup_texts: set[str] = set()

    for unres in unresolved_answer_questions:
        fq_text = str(unres.get("direct_followup_question") or unres.get("statement") or "").strip()
        if not fq_text or _is_rejected_question_text(fq_text):
            continue
        norm_fq = fq_text.lower()
        if norm_fq in seen_followup_texts:
            continue
        seen_followup_texts.add(norm_fq)
        reason = str(unres.get("explanation") or "Pending client confirmation.")
        follow_up_questions.append(
            {
                "id": f"Q-FU-{len(follow_up_questions) + 1:03d}",
                "question": fq_text,
                "related_requirement_id": None,
                "related_category": "Pending confirmation",
                "reason": reason,
                "field_type": "Short text",
                "options": None,
                "priority": infer_question_priority(fq_text, reason, None),
                "status": "pending",
                "editable": True,
            }
        )

    missing_follow_ups = generate_clarification_questions(
        missing_info={"missing_information": remaining_missing},
    )["questions"]
    for mq in missing_follow_ups:
        q_txt = str(mq.get("question") or "").strip()
        if not q_txt or _is_rejected_question_text(q_txt):
            continue
        if q_txt.lower() in seen_followup_texts:
            continue
        seen_followup_texts.add(q_txt.lower())
        follow_up_questions.append(mq)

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
