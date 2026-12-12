import json
import re
from typing import Any

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database.repository import get_project_analysis_data
from app.extraction.extractor import extract_requirements
from app.forms.response_service import get_project_form_responses, split_answer_clauses
from app.models.project import ExecutionReport
from app.nlp.localization import localize_report_dict, normalize_lang_code
from app.nlp.preprocessing import (
    derive_project_title,
    preprocess_description,
    strip_chat_headers_and_greetings,
)
from app.schemas.project import (
    ExecutionReportResponse,
    ExecutionReportSections,
)
from app.services.impact_service import (
    annotate_report_tasks_with_impact,
    get_project_impact_tracking,
)
from app.services.reanalysis_service import (
    _content_tokens as _reanalysis_content_tokens,
    get_latest_reanalysis,
    interpret_answer_in_context,
    run_post_clarification_reanalysis,
)

_KNOWN_TECHNOLOGIES: tuple[str, ...] = (
    "Python",
    "FastAPI",
    "Django",
    "Flask",
    "React",
    "Next.js",
    "Vue",
    "Angular",
    "Node.js",
    "PostgreSQL",
    "SQLite",
    "MySQL",
    "MongoDB",
    "Redis",
    "OAuth",
    "SSO",
    "JWT",
    "AWS",
    "GCP",
    "Azure",
    "Vercel",
    "Netlify",
    "Docker",
    "Kubernetes",
    "HTTPS",
)

_KNOWN_INTEGRATIONS: tuple[tuple[str, str], ...] = (
    ("Stripe", "Payment gateway integration (Stripe)"),
    ("PayPal", "Payment gateway integration (PayPal)"),
    ("Razorpay", "Payment gateway integration (Razorpay)"),
    ("UPI", "Payment method support (UPI)"),
    ("Credit or debit card", "Payment method support (Credit/Debit Card)"),
    ("Cash on delivery", "Payment method support (Cash on Delivery)"),
    ("Net banking", "Payment method support (Net Banking)"),
    ("WhatsApp", "Messaging/notification channel integration (WhatsApp)"),
    ("Google Calendar", "Calendar synchronization integration (Google Calendar)"),
    ("Twilio", "SMS/communication integration (Twilio)"),
    ("SendGrid", "Email delivery integration (SendGrid)"),
)

_SECURITY_NFR_PATTERN = re.compile(
    r"\b(?:encrypt(?:ed|ion)?|ssl|tls|https|gdpr|hipaa|soc\s*2|security|privacy|sensitive|plain-?text|auth|csrf|rate limit)\b",
    re.IGNORECASE,
)

_PERFORMANCE_RELIABILITY_NFR_PATTERN = re.compile(
    r"\b(?:fast|speed|latency|response\s+time|load\s+time|throughput|milliseconds?|seconds?|ms|scalable|scalability|concurrent|performance|uptime|availability|available|downtime|fault-?tolerant|backup|recovery|reliable|reliability|responsive|mobile-?friendly)\b|\b99(?:\.\d+)?%",
    re.IGNORECASE,
)

_UI_DESIGN_PATTERN = re.compile(
    r"\b(?:dark mode|light mode|minimalist|theme|color|palette|layout|mobile-?friendly|responsive|ui|ux|design|branding|logo|font|visual\s+style|visual\s+design|warm\s+and\s+welcoming|bold\s+and\s+modern|clean\s+and\s+minimalist|brand\s+or\s+logo)\b",
    re.IGNORECASE,
)

_CONSTRAINT_PATTERN = re.compile(
    r"\b(?:cannot|must not|without|only|deadline|launch|gdpr|hipaa|uptime|99(?:\.\d+)?%|budget|compliance)\b",
    re.IGNORECASE,
)


def _to_actionable_requirement(statement: str) -> tuple[str, bool]:
    """Convert raw Q->A client confirmation strings into actionable developer specs.

    Returns (actionable_text, is_excluded). Client questions never pass through verbatim.
    """
    cleaned = statement.strip()
    if cleaned.lower().startswith("client confirmed not required:"):
        topic = cleaned.split(":", 1)[1].strip().rstrip("?")
        topic = re.sub(
            r"^(?:do you need|will the platform handle|are there any)\s+",
            "",
            topic,
            flags=re.IGNORECASE,
        )
        return f"Out of scope (client confirmed not required): {topic}", True

    if cleaned.lower().startswith("client confirmed required:"):
        topic = cleaned.split(":", 1)[1].strip().rstrip("?")
        topic = re.sub(
            r"^(?:do you need|will the platform handle|are there any)\s+",
            "",
            topic,
            flags=re.IGNORECASE,
        )
        return f"Support {topic}", False

    if " -> " in cleaned:
        question_part, answer_part = cleaned.split(" -> ", 1)
        actionable, _, is_excluded = interpret_answer_in_context(question_part, answer_part)
        return actionable, is_excluded

    if "?" in cleaned:
        stripped = re.sub(r"\?$", "", cleaned).strip()
        return f"Clarified scope item: {stripped}", False

    return cleaned, False


_DEDUP_STOP_WORDS = {
    "the", "a", "an", "to", "for", "of", "and", "or", "in", "on", "is", "are",
    "be", "should", "must", "can", "will", "would", "want", "need", "able",
    "support", "implement", "provide", "client", "confirmed", "customers", "users",
}


def _dedup_tokens(text: str) -> set[str]:
    return {
        t
        for t in re.findall(r"[a-z0-9]+", text.lower())
        if t not in _DEDUP_STOP_WORDS and len(t) > 2
    }


def _is_duplicate_text(candidate: str, seen_texts: set[str], seen_token_sets: list[set[str]]) -> bool:
    norm = re.sub(r"\s+", " ", candidate).strip().rstrip(".!?").lower()
    if not norm or norm in seen_texts:
        return True
    tokens = _dedup_tokens(norm)
    if tokens:
        for prev in seen_token_sets:
            if prev and len(tokens & prev) / max(len(tokens), len(prev)) >= 0.78:
                return True
    seen_texts.add(norm)
    if tokens:
        seen_token_sets.append(tokens)
    return False


def _extract_explicit_integrations(
    evidence_sources: list[tuple[str, str]],
    retracted_features: list[str] | None = None,
) -> list[dict[str, str]]:
    """Identify payment methods and external service integrations from client text."""
    found: list[dict[str, str]] = []
    seen: set[str] = set()
    retracted_lower = {r.strip().lower() for r in (retracted_features or []) if r and r.strip()}

    for name, label in _KNOWN_INTEGRATIONS:
        key = name.lower()
        if key in retracted_lower or any(key in r or r in key for r in retracted_lower):
            continue
        pattern = re.compile(rf"\b{re.escape(name)}\b", re.IGNORECASE)
        for text, source_label in evidence_sources:
            if pattern.search(text):
                if key not in seen:
                    seen.add(key)
                    found.append(
                        {
                            "statement": label,
                            "integration": name,
                            "evidence": source_label,
                        }
                    )
                break
    return found


_REPORT_META_INTRO_RE = re.compile(
    r"^(?:sharing\s+(?:[a-z]+\s+){0,2}(?:notes|minutes|updates?|summary|recap)\s+from\s+(?:our|the|a)\s+[^.!?\n]{1,60}?\bfor\s+(?:the\s+)?|"
    r"here\s+(?:are|is)\s+(?:[a-z]+\s+){0,2}(?:notes|minutes|recap)\s+(?:from|for)\s+[^.!?\n]{1,60}?[:,—–-]\s*|"
    r"following\s+up\s+on\s+[^.!?\n]{1,60}?[:,—–-]\s*)",
    re.IGNORECASE,
)


def _strip_report_meta_intro(text: str) -> str:
    cleaned = strip_chat_headers_and_greetings((text or "").strip())
    return _REPORT_META_INTRO_RE.sub("", cleaned).strip(" .,:-–—")


def _base_pending_question(text: str) -> str:
    """Normalize a pending question string to its base prompt for deduplication."""
    cleaned = re.sub(
        r"\s*\((?:Pending\s+client\s+confirmation|follow\s+up\s+on\s+remaining/excluded\s+scope|Details|conditional_approval|deferred|evasive|vague|contradictory)\s*:.*?\)\s*$",
        "",
        (text or "").strip(),
        flags=re.IGNORECASE,
    )
    return re.sub(r"\s+", " ", cleaned).strip().lower()


def _build_concise_overview(
    project_name: str | None,
    original_description: str,
    business_reqs: list[dict[str, Any]],
    functional_count: int,
    ui_count: int,
    tech_count: int,
    nfr_count: int = 0,
    pending_count: int = 0,
    cleaned_summary_source: str | None = None,
    functional_reqs: list[dict[str, Any]] | None = None,
) -> str:
    """Build a concise 1-2 sentence executive overview without repeating the full brief."""
    summary_base = _strip_report_meta_intro(
        cleaned_summary_source.strip()
        if cleaned_summary_source and cleaned_summary_source.strip()
        else original_description.strip()
    )
    first_sentence = re.split(r"(?<=[.!?])\s+|\n+", summary_base)[0].strip() if summary_base else ""
    if len(first_sentence) > 140:
        first_sentence = first_sentence[:137].rstrip() + "..."
    valid_business = [
        b["statement"]
        for b in business_reqs
        if b.get("statement") and not _REPORT_META_INTRO_RE.match(str(b["statement"]).strip())
    ]
    valid_func = [
        f["statement"]
        for f in (functional_reqs or [])
        if f.get("statement") and not f.get("is_excluded")
    ]
    lead = (
        valid_business[0]
        if valid_business
        else (valid_func[0] if valid_func else (first_sentence or "Project execution blueprint"))
    )
    clean_proj_name = _strip_report_meta_intro(project_name or "") if project_name else ""
    if clean_proj_name and "—" in clean_proj_name:
        short_name = clean_proj_name.split("—", 1)[0].strip()
        if short_name and len(short_name.split()) <= 4:
            clean_proj_name = short_name
    title_prefix = f"{clean_proj_name}: " if clean_proj_name else ""
    parts = [f"{title_prefix}{lead.rstrip('.')}."]
    scope_bits: list[str] = []
    if functional_count:
        scope_bits.append(f"{functional_count} core functional requirement(s)")
    if ui_count:
        scope_bits.append(f"{ui_count} UI/UX specification(s)")
    if nfr_count:
        scope_bits.append(f"{nfr_count} non-functional specification(s)")
    if tech_count:
        scope_bits.append(f"{tech_count} technical/infrastructure item(s)")
    if scope_bits:
        status_note = (
            f" {pending_count} decision(s) remain pending client confirmation."
            if pending_count
            else " All tracked client decisions are confirmed."
        )
        parts.append(f"Confirmed scope covers {', '.join(scope_bits)}.{status_note}")
    return " ".join(parts)


def _extract_explicit_technologies(
    evidence_sources: list[tuple[str, str]],
) -> list[dict[str, str]]:
    """Identify technologies explicitly supported by client-provided text."""
    found: list[dict[str, str]] = []
    seen: set[str] = set()

    for tech in _KNOWN_TECHNOLOGIES:
        pattern = re.compile(rf"\b{re.escape(tech)}\b", re.IGNORECASE)
        for text, source_label in evidence_sources:
            if pattern.search(text):
                key = tech.lower()
                if key not in seen:
                    seen.add(key)
                    found.append(
                        {
                            "technology": tech,
                            "evidence": source_label,
                        }
                    )
                break
    return found


def _serialize_report(
    record: ExecutionReport,
    output_language: str = "en",
    db: Session | None = None,
) -> ExecutionReportResponse:
    """Convert a persisted ExecutionReport ORM object into its localized Pydantic response."""
    raw_sections = json.loads(record.report_json)
    impact_tracking = get_project_impact_tracking(db, record.project_id) if db is not None else None
    if impact_tracking and impact_tracking.get("has_post_approval_changes"):
        raw_sections["development_tasks"] = annotate_report_tasks_with_impact(
            list(raw_sections.get("development_tasks") or []),
            impact_tracking,
        )
    localized_dict = localize_report_dict(raw_sections, normalize_lang_code(output_language))
    sections = ExecutionReportSections.model_validate(localized_dict)
    return ExecutionReportResponse(
        report_id=record.id,
        project_id=record.project_id,
        reanalysis_id=record.reanalysis_id,
        report_status=record.report_status,
        version=record.version,
        output_language=normalize_lang_code(output_language),
        created_at=record.created_at,
        updated_at=record.updated_at,
        report=sections,
        impact_tracking=impact_tracking,
        impacted_tasks=list((impact_tracking or {}).get("impacted_tasks") or []),
    )


def generate_execution_report(
    db: Session,
    project_id: int,
    project_name: str | None = None,
    regenerate: bool = False,
    lang: str | None = None,
) -> ExecutionReportResponse:
    """Generate and persist a concise, developer-focused project execution blueprint."""
    analysis_data = get_project_analysis_data(db, project_id)
    if analysis_data is None:
        raise LookupError(f"Project with ID {project_id} was not found.")

    project = analysis_data["project"]
    initial_requirements = analysis_data["requirements"]
    initial_missing = analysis_data["missing_information"]
    initial_questions = analysis_data["clarification_questions"]

    if not initial_requirements and not initial_missing:
        raise ValueError(
            f"Project {project_id} has no analysis data. Run project analysis first."
        )

    existing_report = db.scalars(
        select(ExecutionReport).where(ExecutionReport.project_id == project_id)
    ).first()
    if existing_report is not None and not regenerate:
        raise FileExistsError(
            f"An execution report already exists for project {project_id}. "
            "Set regenerate=true to update it."
        )

    reanalysis = None
    try:
        reanalysis = get_latest_reanalysis(db, project_id)
    except LookupError:
        try:
            _, responses = get_project_form_responses(db, project_id)
            if responses:
                reanalysis = run_post_clarification_reanalysis(db, project_id)
        except LookupError:
            reanalysis = None

    preprocessed_brief = preprocess_description(project.original_description)
    effective_extracted = extract_requirements(preprocessed_brief)
    retracted_features: list[str] = list(effective_extracted.get("retracted_features") or [])
    active_brief_statements = [
        r["statement"]
        for r in (effective_extracted.get("requirements") or [])
        if r.get("statement")
    ]
    cleaned_summary_source = (
        active_brief_statements[0]
        if active_brief_statements
        else preprocessed_brief.get("cleaned_text", "")
    )

    functional_reqs: list[dict[str, Any]] = []
    non_functional_reqs: list[dict[str, Any]] = []
    infrastructure_reqs: list[dict[str, Any]] = []
    technical_reqs: list[dict[str, Any]] = []
    business_reqs: list[dict[str, Any]] = []
    constraint_reqs: list[dict[str, Any]] = []
    ui_design_reqs: list[dict[str, str]] = []
    seen_ui: set[str] = set()
    seen_req_texts: set[str] = set()
    seen_req_token_sets: list[set[str]] = []
    evidence_sources: list[tuple[str, str]] = (
        [
            (r["statement"], f"Original brief: {r['source_sentence']}")
            for r in (effective_extracted.get("requirements") or [])
            if r.get("statement")
        ]
        if effective_extracted.get("requirements")
        else [
            (
                preprocessed_brief.get("cleaned_text") or project.original_description,
                f"Original description: {preprocessed_brief.get('cleaned_text') or project.original_description}",
            )
        ]
    )

    def _maybe_add_ui(text: str, evidence: str) -> None:
        if _UI_DESIGN_PATTERN.search(text):
            norm = text.strip().lower()
            if norm in seen_ui:
                return
            tokens = _dedup_tokens(norm)
            if tokens and any(
                len(tokens & _dedup_tokens(existing["requirement"])) / max(len(tokens), 1) >= 0.7
                for existing in ui_design_reqs
            ):
                return
            seen_ui.add(norm)
            ui_design_reqs.append({"requirement": text.strip(), "evidence": evidence})

    def _route_requirement(category: str, entry: dict[str, Any]) -> None:
        stmt = entry["statement"]
        if _is_duplicate_text(stmt, seen_req_texts, seen_req_token_sets):
            return

        if category == "Non-functional":
            if _UI_DESIGN_PATTERN.search(stmt) and not re.search(
                r"\b(?:uptime|latency|99(?:\.\d+)?%|response\s+time|load\s+time|throughput|scalable|concurrent|encrypt|https|ssl|tls|security)\b",
                stmt,
                re.IGNORECASE,
            ):
                _maybe_add_ui(stmt, entry["evidence"])
            else:
                non_functional_reqs.append(entry)
        elif category == "UI/UX":
            norm = stmt.strip().lower()
            if norm not in seen_ui:
                seen_ui.add(norm)
                ui_design_reqs.append({"requirement": stmt.strip(), "evidence": entry["evidence"]})
        elif category == "Infrastructure":
            infrastructure_reqs.append(entry)
        elif category == "Technical":
            technical_reqs.append(entry)
        elif category == "Constraint":
            constraint_reqs.append(entry)
        elif category == "Business":
            business_reqs.append(entry)
        else:
            functional_reqs.append(entry)
            _maybe_add_ui(stmt, entry["evidence"])

    if reanalysis is not None:
        for req in reanalysis.updated_requirements:
            if req.get("validation_status") in {"Supported", "Confirmed"}:
                clarification = req.get("client_clarification")
                stmt = req.get("normalized_text") or req["requirement_text"]
                if clarification and req.get("category") not in {"UI/UX", "Non-functional"}:
                    # Merge clarification context cleanly without creating a second requirement
                    stmt = f"{stmt.rstrip('.')} ({clarification})"
                entry = {
                    "statement": stmt,
                    "status": req["validation_status"],
                    "evidence": req["supporting_evidence"],
                    "client_clarification": clarification,
                }
                _route_requirement(req.get("category") or "Functional", entry)
                if clarification:
                    _maybe_add_ui(
                        clarification,
                        f"Client clarification: {clarification}",
                    )

        for conf in reanalysis.newly_confirmed_requirements:
            # Skip items that already elaborated an existing requirement, unless it is a UI/UX direction
            if conf.get("category") != "UI/UX" and (
                conf.get("is_elaboration") or conf.get("related_requirement_id") is not None
            ):
                continue
            actionable_stmt, is_excluded = _to_actionable_requirement(
                conf.get("normalized_statement") or conf["statement"]
            )
            entry = {
                "statement": actionable_stmt,
                "status": conf["status"],
                "evidence": conf["supporting_evidence"],
                "is_client_confirmed": True,
                "is_excluded": is_excluded or bool(conf.get("is_excluded")),
            }
            _route_requirement(conf.get("category") or "Functional", entry)

        for ref in reanalysis.client_response_references:
            parsed_ref = split_answer_clauses(str(ref.get("answer") or ""))
            if not parsed_ref["has_substantive"]:
                continue
            subst_text = parsed_ref["substantive_answer"]
            evidence_sources.append(
                (
                    f"{ref['question_text']} {subst_text}",
                    f"Client response #{ref['response_id']}: {subst_text}",
                )
            )
            _maybe_add_ui(
                subst_text,
                f"Client response #{ref['response_id']} to '{ref['question_text']}'",
            )

        remaining_missing = reanalysis.remaining_missing_information
        unresolved_questions = reanalysis.updated_clarification_questions
        ai_recommendations = [
            {
                "label": "AI Recommendation",
                "is_client_confirmed": False,
                "category": rec.get("category", "General"),
                "recommendation": rec.get("recommendation", ""),
            }
            for rec in reanalysis.ai_recommendations
        ]
    else:
        for req in initial_requirements:
            if req.validation_status == "Supported":
                entry = {
                    "statement": getattr(req, "normalized_text", None) or req.requirement_text,
                    "status": req.validation_status,
                    "evidence": req.supporting_evidence,
                    "client_clarification": None,
                }
                _route_requirement(req.category or "Functional", entry)

        remaining_missing = [
            {
                "id": m.id,
                "category": m.category,
                "description": m.description,
                "reason": m.reason,
                "suggested_question": m.suggested_question,
            }
            for m in initial_missing
        ]
        unresolved_questions = [
            {
                "id": q.id,
                "question": q.question_text,
                "status": q.status,
                "reason": q.reason,
            }
            for q in initial_questions
            if q.status != "Rejected"
        ]
        ai_recommendations = [
            {
                "label": "AI Recommendation",
                "is_client_confirmed": False,
                "category": m.category,
                "recommendation": (
                    f"Clarify '{m.category}' ({m.description}) before finalizing estimates."
                ),
            }
            for m in initial_missing
        ]

    explicit_techs = _extract_explicit_technologies(evidence_sources)
    explicit_integrations = _extract_explicit_integrations(
        evidence_sources,
        retracted_features=retracted_features,
    )

    # Deduplicate pending client decisions: remove ONLY fully-resolved, unconditional answers and rejected questions
    rejected_q_texts = {
        q.question_text.strip().lower()
        for q in initial_questions
        if (q.status or "").strip().lower() == "rejected"
    }
    rejected_q_tokens = [
        _reanalysis_content_tokens(q.question_text)
        for q in initial_questions
        if (q.status or "").strip().lower() == "rejected"
    ]

    def _matches_rejected(text: str) -> bool:
        norm = text.strip().lower()
        if not norm:
            return False
        if norm in rejected_q_texts:
            return True
        tokens = _reanalysis_content_tokens(norm)
        if tokens:
            for r_tok in rejected_q_tokens:
                if r_tok and len(tokens & r_tok) / max(len(tokens), len(r_tok)) >= 0.75:
                    return True
        return False

    fully_answered_q_texts: set[str] = set()
    answered_token_sets: list[set[str]] = []
    if reanalysis is not None:
        for ref in reanalysis.client_response_references:
            parsed_ref = split_answer_clauses(str(ref.get("answer") or ""))
            is_uncond = (ref.get("reply_classification") or {}).get("is_unconditional", True)
            if parsed_ref["has_substantive"] and not parsed_ref["has_conditional"] and is_uncond:
                base_ans_q = _base_pending_question(ref["question_text"])
                fully_answered_q_texts.add(base_ans_q)
                tok = _reanalysis_content_tokens(base_ans_q)
                if tok:
                    answered_token_sets.append(tok)

    def _is_already_seen_or_answered(q_str: str, seen_bases: set[str], seen_tokens: list[set[str]]) -> bool:
        base = _base_pending_question(q_str)
        if not base or base in fully_answered_q_texts or base in seen_bases:
            return True
        toks = _reanalysis_content_tokens(base)
        if toks:
            if any(len(toks & ans_t) / max(len(toks), len(ans_t)) >= 0.78 for ans_t in answered_token_sets):
                return True
            if any(len(toks & prev_t) / max(len(toks), len(prev_t)) >= 0.78 for prev_t in seen_tokens):
                return True
        return False

    deduped_unanswered: list[dict[str, Any]] = []
    seen_pending_texts: set[str] = set()
    seen_pending_token_sets: list[set[str]] = []
    for q in unresolved_questions:
        if str(q.get("status") or "").strip().lower() == "rejected":
            continue
        q_str = str(q.get("question") or q.get("statement") or "").strip()
        if (
            not q_str
            or _is_already_seen_or_answered(q_str, seen_pending_texts, seen_pending_token_sets)
            or _matches_rejected(q_str)
        ):
            continue
        base_q = _base_pending_question(q_str)
        seen_pending_texts.add(base_q)
        toks = _reanalysis_content_tokens(base_q)
        if toks:
            seen_pending_token_sets.append(toks)
        deduped_unanswered.append(q)

    deduped_missing: list[dict[str, Any]] = []
    seen_missing_cats: set[str] = set()
    for m in remaining_missing:
        cat = str(m.get("category") or "").strip()
        sugg = str(m.get("suggested_question") or "").strip()
        if cat.lower() in seen_missing_cats and cat.lower() not in {"conflicting requirements", "conditional dependency"}:
            continue
        if sugg and (
            _is_already_seen_or_answered(sugg, seen_pending_texts, seen_pending_token_sets)
            or _matches_rejected(sugg)
        ):
            continue
        if sugg:
            base_s = _base_pending_question(sugg)
            seen_pending_texts.add(base_s)
            toks = _reanalysis_content_tokens(base_s)
            if toks:
                seen_pending_token_sets.append(toks)
        seen_missing_cats.add(cat.lower())
        deduped_missing.append(m)

    # 1. Project Overview (concise executive summary, not raw brief dump)
    active_functional = [r for r in functional_reqs if not r.get("is_excluded")]
    resolved_proj_name = (
        project_name.strip()
        if project_name and project_name.strip()
        else derive_project_title(project.original_description, project.name)
    )
    resolved_proj_name = _strip_report_meta_intro(
        derive_project_title(project.original_description, resolved_proj_name)
    )
    if resolved_proj_name and "—" in resolved_proj_name:
        short_title = resolved_proj_name.split("—", 1)[0].strip()
        if short_title and len(short_title.split()) <= 4:
            resolved_proj_name = short_title
    clean_business_context = [
        b["statement"]
        for b in business_reqs
        if b.get("statement") and not _REPORT_META_INTRO_RE.match(str(b["statement"]).strip())
    ]
    project_overview = {
        "project_name": (resolved_proj_name or (project_name.strip() if project_name and project_name.strip() else None)),
        "summary": _build_concise_overview(
            project_name=resolved_proj_name,
            original_description=project.original_description,
            business_reqs=business_reqs,
            functional_count=len(active_functional),
            ui_count=len(ui_design_reqs),
            tech_count=len(infrastructure_reqs) + len(explicit_techs) + len(technical_reqs) + len(explicit_integrations),
            nfr_count=len(non_functional_reqs),
            pending_count=len(deduped_unanswered) + len(deduped_missing),
            cleaned_summary_source=cleaned_summary_source,
            functional_reqs=active_functional,
        ),
        "business_context": clean_business_context,
    }

    # 2. Features to Implement
    features_to_implement = [
        {
            "feature": r["statement"],
            "source": "Client-confirmed" if r.get("is_client_confirmed") else "Initial brief",
            "evidence": r["evidence"],
        }
        for r in active_functional
    ]

    # 5. Technical & Non-Functional Requirements (clearly separated)
    seen_integ: set[str] = set()
    integration_and_data: list[dict[str, Any]] = []
    for item in list(technical_reqs) + explicit_integrations:
        norm_i = item["statement"].strip().lower()
        if norm_i not in seen_integ:
            seen_integ.add(norm_i)
            integration_and_data.append(item)

    security_requirements = [
        r for r in non_functional_reqs if _SECURITY_NFR_PATTERN.search(r["statement"])
    ]
    performance_and_reliability = [
        r
        for r in non_functional_reqs
        if _PERFORMANCE_RELIABILITY_NFR_PATTERN.search(r["statement"])
        or not _SECURITY_NFR_PATTERN.search(r["statement"])
    ]

    technical_requirements = {
        "technologies": explicit_techs,
        "non_functional_requirements": non_functional_reqs,
        "performance_and_reliability": performance_and_reliability,
        "security_requirements": security_requirements,
        "infrastructure_and_deployment": infrastructure_reqs,
        "integrations_and_data": integration_and_data,
        "unspecified_technical_details": [],
    }

    # 6. Project-specific Deliverables
    deliverables: list[dict[str, str]] = [
        {
            "deliverable": "Working Web Application" if "website" in project.original_description.lower() or "web" in project.original_description.lower() else "Working Application",
            "scope": f"Implements {len(active_functional)} confirmed functional requirement(s)",
        }
    ]
    if ui_design_reqs:
        deliverables.append(
            {
                "deliverable": "Responsive User Interface",
                "scope": f"{len(ui_design_reqs)} confirmed UI/UX and responsiveness specification(s)",
            }
        )
    if integration_and_data:
        deliverables.append(
            {
                "deliverable": "Payment & External Integrations",
                "scope": f"{len(integration_and_data)} confirmed payment/integration module(s)",
            }
        )
    if any(
        re.search(
            r"\b(?:admin\s+dashboard|admin\s+panel|admin\s+interface|content\s+management|cms|self-service\s+(?:updates?|management)|update\s+(?:menu|items?|prices?|catalog|content)|manage\s+(?:menu|items?|prices?|catalog|schedules?|orders?))\b",
            r["statement"],
            re.IGNORECASE,
        )
        for r in active_functional
    ):
        deliverables.append(
            {
                "deliverable": "Admin & Content Management Interface",
                "scope": "Self-service management of items, pricing, and operational data",
            }
        )
    deliverables.append(
        {
            "deliverable": "Testing & Deployment Documentation",
            "scope": (
                "Automated tests, environment configuration, and hosting/domain deployment guide"
                if infrastructure_reqs
                else "Automated tests and deployment verification checklist"
            ),
        }
    )

    # 7. Development Roadmap (project-specific grouped phases)
    development_tasks: list[dict[str, Any]] = [
        {
            "task_id": "T-01",
            "phase": "Setup",
            "priority": "High",
            "title": "Project foundation and database",
            "description": "Set up project structure, core data models, and environment configuration.",
            "dependencies": [],
            "order": 1,
        }
    ]
    order_counter = 2

    workstreams: list[tuple[str, str, re.Pattern[str], str]] = [
        (
            "Authentication & Users",
            "Authentication and user management",
            re.compile(r"\b(?:register|sign\s*up|log\s*in|login|authentication|access\s+model|roles?|permissions?|rbac)\b", re.IGNORECASE),
            "Implement user access control, authentication flows, and role permissions.",
        ),
        (
            "Core Features",
            "Core application features",
            re.compile(r"\b(?:see|view|display|show|browse|know|menu|catalog|prices?|pricing|location|hours|profile|listing|landing|admin|dashboard|update|manage|edit|order|checkout|cart|book|reserve|schedule|appointment|fulfillment|pickup|delivery)\b", re.IGNORECASE),
            "Build primary user-facing and administrative workflows.",
        ),
        (
            "Integrations",
            "Payment and external integrations",
            re.compile(r"\b(?:pay|payment|stripe|paypal|razorpay|upi|notify|notification|email|sms|whatsapp|integrat|webhook|api|sync)\b", re.IGNORECASE),
            "Integrate payment methods, notification channels, and external services.",
        ),
    ]

    assigned_indices: set[int] = set()
    for phase, title, pattern, base_desc in workstreams:
        matched_stmts: list[str] = []
        for idx, feat in enumerate(active_functional):
            if idx in assigned_indices:
                continue
            if pattern.search(feat["statement"]):
                assigned_indices.add(idx)
                matched_stmts.append(feat["statement"])
        if matched_stmts:
            summary_items = "; ".join(matched_stmts[:3])
            if len(matched_stmts) > 3:
                summary_items += f"; +{len(matched_stmts) - 3} more"
            development_tasks.append(
                {
                    "task_id": f"T-{order_counter:02d}",
                    "phase": phase,
                    "priority": "High",
                    "title": title,
                    "description": f"{base_desc} ({summary_items})",
                    "related_requirements": matched_stmts,
                    "dependencies": ["T-01"],
                    "order": order_counter,
                }
            )
            order_counter += 1

    remaining_feats = [
        feat["statement"]
        for idx, feat in enumerate(active_functional)
        if idx not in assigned_indices
    ]
    if remaining_feats:
        development_tasks.append(
            {
                "task_id": f"T-{order_counter:02d}",
                "phase": "Core Features",
                "priority": "High",
                "title": "Domain-specific workflows",
                "description": f"Implement remaining confirmed features: {'; '.join(remaining_feats[:3])}.",
                "related_requirements": remaining_feats,
                "dependencies": ["T-01"],
                "order": order_counter,
            }
        )
        order_counter += 1

    if ui_design_reqs:
        development_tasks.append(
            {
                "task_id": f"T-{order_counter:02d}",
                "phase": "UI/UX",
                "priority": "High",
                "title": "UI/UX implementation",
                "description": f"Implement confirmed visual styling and responsive layouts ({len(ui_design_reqs)} specification(s)).",
                "related_requirements": [u["requirement"] for u in ui_design_reqs],
                "dependencies": ["T-01"],
                "order": order_counter,
            }
        )
        order_counter += 1

    development_tasks.append(
        {
            "task_id": f"T-{order_counter:02d}",
            "phase": "Verification & Deployment",
            "priority": "Normal",
            "title": "Testing, security and deployment",
            "description": (
                f"Verify {len(non_functional_reqs)} non-functional/security requirement(s), configure infrastructure ({'; '.join(i['statement'] for i in infrastructure_reqs)}), and run end-to-end tests."
                if infrastructure_reqs
                else "Verify non-functional/security requirements, run end-to-end tests, and deploy."
            ),
            "dependencies": [development_tasks[-1]["task_id"]],
            "order": order_counter,
        }
    )

    # 8. Dependencies and Constraints (distinguish confirmed constraints from deferred/excluded scope)
    dependencies_and_constraints: list[dict[str, str]] = []
    seen_constraints: set[str] = set()
    for r in constraint_reqs + functional_reqs + non_functional_reqs:
        if r in constraint_reqs or _CONSTRAINT_PATTERN.search(r["statement"]):
            norm_c = r["statement"].strip().lower()
            if norm_c not in seen_constraints:
                seen_constraints.add(norm_c)
                stmt_low = r["statement"].strip().lower()
                if stmt_low.startswith("deferred scope"):
                    con_type = "Deferred Scope"
                elif stmt_low.startswith("out of scope") or r.get("is_excluded"):
                    con_type = "Excluded Scope"
                else:
                    con_type = "Confirmed Constraint"
                dependencies_and_constraints.append(
                    {
                        "type": con_type,
                        "description": r["statement"],
                        "evidence": r["evidence"],
                    }
                )

    # 9. Unresolved Decisions (deduplicated)
    unresolved_decisions = {
        "unanswered_questions": deduped_unanswered,
        "missing_decisions": deduped_missing,
    }

    # Actionable Checklist
    implementation_checklist = [
        {
            "item": f"Resolve {len(deduped_unanswered)} unanswered question(s) and {len(deduped_missing)} missing decision(s)",
            "completed": len(deduped_unanswered) == 0 and len(deduped_missing) == 0,
        },
        {
            "item": f"Build {len(active_functional)} confirmed functional requirement(s)",
            "completed": False,
        },
        {
            "item": f"Verify {len(non_functional_reqs)} non-functional requirement(s)",
            "completed": False,
        },
        {
            "item": "Complete integration testing and handoff",
            "completed": False,
        },
    ]

    sections = ExecutionReportSections(
        project_overview=project_overview,
        features_to_implement=features_to_implement,
        functional_requirements=functional_reqs,
        ui_and_design_requirements=ui_design_reqs,
        technical_requirements=technical_requirements,
        deliverables=deliverables,
        development_tasks=development_tasks,
        dependencies_and_constraints=dependencies_and_constraints,
        unresolved_decisions=unresolved_decisions,
        ai_recommendations=ai_recommendations,
        implementation_checklist=implementation_checklist,
    )

    target_lang = normalize_lang_code(
        lang or getattr(project, "output_language", "en") or "en"
    )
    if lang:
        project.output_language = target_lang
    # Store canonical English report_json so language switching is lossless and never mutates underlying scope
    serialized_json = sections.model_dump_json()

    try:
        if existing_report is not None:
            existing_report.reanalysis_id = (
                reanalysis.reanalysis_id if reanalysis is not None else None
            )
            existing_report.report_json = serialized_json
            existing_report.version += 1
            existing_report.report_status = "updated"
            record = existing_report
        else:
            record = ExecutionReport(
                project_id=project.id,
                reanalysis_id=reanalysis.reanalysis_id if reanalysis is not None else None,
                report_status="generated",
                report_json=serialized_json,
                version=1,
            )
            db.add(record)

        db.commit()
        db.refresh(record)
    except SQLAlchemyError as exc:
        db.rollback()
        raise RuntimeError("Failed to persist project execution report.") from exc

    return _serialize_report(record, output_language=target_lang, db=db)


def get_project_report(
    db: Session,
    project_id: int,
    lang: str | None = None,
) -> ExecutionReportResponse:
    """Retrieve the persisted execution report, optionally localized to a target output language."""
    analysis_data = get_project_analysis_data(db, project_id)
    if analysis_data is None:
        raise LookupError(f"Project with ID {project_id} was not found.")

    project = analysis_data["project"]
    record = db.scalars(
        select(ExecutionReport).where(ExecutionReport.project_id == project_id)
    ).first()
    if record is None:
        raise LookupError(f"No execution report found for project {project_id}.")

    target_lang = normalize_lang_code(
        lang or getattr(project, "output_language", "en") or "en"
    )
    if lang and getattr(project, "output_language", "en") != target_lang:
        project.output_language = target_lang
        db.commit()

    return _serialize_report(record, output_language=target_lang, db=db)
