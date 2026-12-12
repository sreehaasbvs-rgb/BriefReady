import re
from typing import Any

from app.extraction.conflicts import (
    detect_conditional_dependencies,
    detect_contradictions,
    detect_named_roles,
)
from app.nlp.preprocessing import preprocess_description

PRIORITY_RANK: dict[str, int] = {
    "High": 0,
    "Medium": 1,
    "Low": 2,
}

ALLOWED_QUESTION_PRIORITIES: dict[str, str] = {
    "high": "High",
    "medium": "Medium",
    "low": "Low",
}

_HIGH_PRIORITY_CATEGORIES: set[str] = {
    "Conflicting requirements",
    "Conditional dependency",
    "Payment requirements",
    "Billing workflow",
    "Authentication",
    "Security",
    "User roles and permissions",
    "Order fulfillment",
    "Timeline and scope",
    "Dashboard access",
    "Attendance workflow",
}

_LOW_PRIORITY_CATEGORIES: set[str] = {
    "Deployment",
    "Maintenance",
}

_HIGH_PRIORITY_TEXT_PATTERN = re.compile(
    r"\b(?:conflicts?|conflicting|payment|pay|access|sensitive|launch\s+timeframe|orders?|bookings?|deliver|delivery|existing\s+tools)\b",
    re.IGNORECASE,
)

_LOW_PRIORITY_TEXT_PATTERN = re.compile(
    r"\b(?:domain|hosting|post-launch|after\s+launch|update\s+content)\b",
    re.IGNORECASE,
)


def normalize_question_priority(priority: str | None) -> str:
    """Validate and normalize a clarification question priority."""
    if priority is None:
        return "Medium"
    key = priority.strip().lower()
    if key not in ALLOWED_QUESTION_PRIORITIES:
        raise ValueError(
            f"Invalid question priority '{priority}'. Must be one of: High, Medium, Low."
        )
    return ALLOWED_QUESTION_PRIORITIES[key]


def infer_question_priority(
    question_text: str,
    reason: str = "",
    category: str | None = None,
) -> str:
    """Determine High/Medium/Low priority for a clarification question."""
    if category in _HIGH_PRIORITY_CATEGORIES:
        return "High"
    if category in _LOW_PRIORITY_CATEGORIES:
        return "Low"

    combined = f"{question_text} {reason}"
    if _HIGH_PRIORITY_TEXT_PATTERN.search(combined):
        return "High"
    if _LOW_PRIORITY_TEXT_PATTERN.search(combined):
        return "Low"
    return "Medium"


def _normalize_question(text: str) -> str:
    """Normalize question text for duplicate detection."""
    return re.sub(r"\s+", " ", text).strip().lower()


def _ensure_question_mark(text: str) -> str:
    """Ensure a generated question ends with a single question mark."""
    cleaned = text.strip().rstrip(".!")
    if not cleaned.endswith("?"):
        cleaned = f"{cleaned}?"
    return cleaned


_TECH_JARGON_IN_STMT = re.compile(
    r"\b(?:api|database|rbac|oauth|jwt|sqlite|postgresql|mysql|mongodb|backend|ssl|tls|ci/cd)\b",
    re.IGNORECASE,
)

_VAGUE_VISUAL_PATTERN = re.compile(
    r"\b(?:modern|nice|good|better|attractive|clean|cool|sleek|awesome|look|design|style|aesthetic)\b",
    re.IGNORECASE,
)
_CONTENT_UPDATE_PATTERN = re.compile(
    r"\b(?:update|edit|manage|change)\b.*\b(?:menu|catalog|catalogue|products?|prices?|pricing|blog|portfolio|cms|storefront|listings?)\b",
    re.IGNORECASE,
)
_SPEED_PATTERN = re.compile(
    r"\b(?:fast|quick|speed|latency|load\s+time|response\s+time|performance)\b",
    re.IGNORECASE,
)
_TIMELINE_BUDGET_PATTERN = re.compile(
    r"\b(?:budget|as\s+soon\s+as\s+possible|asap|timeline|deadline|launch)\b",
    re.IGNORECASE,
)
_ORDER_FLOW_PATTERN = re.compile(
    r"\b(?:order|book|booking|reserve|purchase|checkout)\b",
    re.IGNORECASE,
)
_PAYMENT_METHOD_SPECIFIED_PATTERN = re.compile(
    r"\b(?:stripe|paypal|razorpay|square|upi|net\s*banking|cash\s*on\s*delivery|cod|"
    r"credit\s*(?:or\s+debit\s*)?card|debit\s*card|payment\s*gateway|apple\s*pay|"
    r"google\s*pay|no\s+payments?)\b",
    re.IGNORECASE,
)
_DELIVERY_SLA_TRIGGER = re.compile(
    r"\b(?:fast\s+delivery|express\s+delivery)\b",
    re.IGNORECASE,
)
_DELIVERY_SLA_SPECIFIED = re.compile(
    r"\b(?:minutes?|mins?|hours?|hrs?|same-?day|next-?day|radius|zones?|"
    r"coverage\s+area|service\s+area|delivery\s+area|"
    r"\d+\s*(?:km|kms|kilometers?|kilometres?|miles?)|pin\s*codes?|zip\s*codes?)\b",
    re.IGNORECASE,
)
_CONCRETE_UI_STYLE_PATTERN = re.compile(
    r"(?:#[0-9a-f]{3,8}\b|"
    r"\b(?:dark[\s-]+mode|light[\s-]+mode|high[\s-]+contrast|minimalist|brand\s+colors?|"
    r"color\s*(?:palette|scheme)|monochrome|wireframe|typography|brand\s+guidelines)\b|"
    r"\b(?:red|amber|orange|green|blue|teal|coral|gold|navy)\s*"
    r"(?:/\s*(?:red|amber|orange|green|blue|coral)\s+)?(?:badges?|buttons?|theme|accent|indicators?|highlights?)\b)",
    re.IGNORECASE,
)
_RETAIL_CONTEXT_PATTERN = re.compile(
    r"\b(?:cart|shopping\s+cart|checkout|storefront|online\s+store|e-?commerce|"
    r"shop|menu|catalog|catalogue|food\s+orders?|place\s+orders?|online\s+ordering|"
    r"book|booking|reserve|appointments?|jewelry|merchandise|retail|buy|sell)\b",
    re.IGNORECASE,
)


def _extract_question_subject(statement: str, max_len: int = 62) -> str:
    """Return a clean, readable quoted subject phrase from a statement (never blank)."""
    clean = re.sub(
        r"^(?:also|need\s+(?:a|an|to)|we\s+want\s+(?:a|an|to)?|wait|actually|otherwise\s+we\s+will)\b[\s,:\-–—]*",
        "",
        statement.strip(),
        flags=re.IGNORECASE,
    )
    clean = re.sub(r"\s+", " ", clean).strip(" .!?,;:\"'")
    if not clean:
        clean = re.sub(r"\s+", " ", statement).strip(" .!?,;:\"'") or "this item"
    if len(clean) <= max_len:
        return clean
    cutoff = clean[: max_len - 3].rsplit(" ", 1)[0]
    return f"{cutoff or clean[: max_len - 3]}..."


_FALLBACK_STOPWORDS: set[str] = {
    "the", "a", "an", "to", "for", "of", "and", "or", "in", "on", "at", "by",
    "from", "with", "is", "are", "was", "were", "be", "been", "should", "must",
    "can", "will", "would", "could", "we", "i", "our", "my", "they", "their",
    "you", "your", "it", "this", "that", "these", "those", "also", "then", "so",
    "as", "but", "if", "when", "fair", "point", "good", "catch", "agreed",
    "makes", "sense", "sounds", "notes", "sharing", "review", "noted", "here",
    "some", "only", "very", "just", "half", "time", "around",
}
_DOMAIN_NOUN_OR_ACTION_RE = re.compile(
    r"\b(?:system|platform|portal|dashboard|app|website|workflow|workflows|process|"
    r"feature|module|tool|service|screen|report|reports|log|logs|check[\s-]?in|"
    r"attendance|billing|invoice|notification|notifications|alert|alerts|sync|"
    r"upload|download|export|import|manage|track|verify|scan|assign|approve|"
    r"book|order|pay|access|user|users|worker|workers|driver|drivers|admin|"
    r"client|clients|customer|customers|student|students|patient|patients|"
    r"sensor|sensors|escalation|rule|rules|permit|permits|checklist|inspection)\b",
    re.IGNORECASE,
)


def _has_meaningful_fallback_content(statement: str) -> bool:
    """Return True only if statement has >= 5 non-stopword tokens and a domain noun/action verb."""
    tokens = [
        tok
        for tok in re.findall(r"[a-z0-9]+", statement.lower())
        if tok not in _FALLBACK_STOPWORDS and len(tok) > 1
    ]
    return len(tokens) >= 5 and bool(_DOMAIN_NOUN_OR_ACTION_RE.search(statement))


def _build_requirement_question(
    statement: str,
    reason: str,
    *,
    payment_specified: bool = False,
    delivery_sla_specified: bool = False,
    design_cues_specified: bool = False,
    has_ui_ux_req: bool = False,
    retail_context: bool = False,
) -> tuple[str | None, str, list[str] | None]:
    """Create a specific, non-technical clarification question for an unclear requirement.

    Returns (question_text, field_type, options) without parroting the raw brief.
    """
    clean_stmt = statement.strip().rstrip(".!?")
    subject = _extract_question_subject(clean_stmt)
    lower_reason = reason.lower()

    if "conflicts" in lower_reason:
        return (
            _ensure_question_mark(
                f'Your brief has conflicting rules around "{subject}" — which behavior should apply for v1?'
            ),
            "Long text",
            None,
        )

    if re.search(r"\bnotification\s+types?\b", clean_stmt, re.IGNORECASE):
        return (
            _ensure_question_mark("What types of notifications are required?"),
            "Multiple choice",
            [
                "Attendance alerts",
                "Marks updates",
                "Timetable changes",
                "Announcements",
                "Other",
            ],
        )

    if _TECH_JARGON_IN_STMT.search(clean_stmt):
        return (
            _ensure_question_mark(
                f'For "{subject}", do you have existing tools, credentials, or accounts to connect with, or should we set those up for you?'
            ),
            "Single choice",
            [
                "We already have them",
                "Please set them up for us",
                "Not sure yet",
                "Other",
            ],
        )

    if _VAGUE_VISUAL_PATTERN.search(clean_stmt) and not (design_cues_specified or has_ui_ux_req):
        return (
            _ensure_question_mark(
                "What visual style, color palette, or brand feel would you like for the design?"
            ),
            "Single choice",
            [
                "Clean and minimalist",
                "Warm and welcoming",
                "Bold and modern",
                "Match my existing brand or logo",
                "Not sure yet",
                "Other",
            ],
        )

    if _CONTENT_UPDATE_PATTERN.search(clean_stmt) and (
        retail_context
        or re.search(r"\b(?:menu|catalog|catalogue|pricing|prices?|blog|portfolio|cms|storefront|listings?)\b", clean_stmt, re.IGNORECASE)
    ):
        return (
            _ensure_question_mark(
                "Would you like to update items, prices, or content yourself through an admin dashboard?"
            ),
            "Single choice",
            [
                "Yes, via an easy-to-use admin dashboard",
                "No, a developer will handle updates",
                "Not sure yet",
                "Other",
            ],
        )

    if _DELIVERY_SLA_TRIGGER.search(clean_stmt):
        if not delivery_sla_specified and not _DELIVERY_SLA_SPECIFIED.search(clean_stmt):
            return (
                _ensure_question_mark(
                    "What target delivery time window (for example, 30 minutes or same-day) and delivery radius or service zones should apply for fast delivery?"
                ),
                "Short text",
                None,
            )

    if _SPEED_PATTERN.search(clean_stmt) and not _DELIVERY_SLA_TRIGGER.search(clean_stmt):
        return (
            _ensure_question_mark(
                "What level of speed or simultaneous usage should we plan for?"
            ),
            "Single choice",
            [
                "Standard fast loading for small to medium traffic",
                "High traffic with real-time responsiveness",
                "Not sure yet",
                "Other",
            ],
        )

    if _TIMELINE_BUDGET_PATTERN.search(clean_stmt):
        return (
            _ensure_question_mark(
                "What is your target launch timeframe, and would you prefer to launch core features first?"
            ),
            "Single choice",
            [
                "Launch core features first within 2-4 weeks",
                "Full-featured launch within 1-2 months",
                "Flexible timeline based on scope",
                "Not sure yet",
                "Other",
            ],
        )

    if (
        _ORDER_FLOW_PATTERN.search(clean_stmt)
        and retail_context
        and not payment_specified
        and not _PAYMENT_METHOD_SPECIFIED_PATTERN.search(clean_stmt)
    ):
        return (
            _ensure_question_mark(
                "Should customers complete orders or bookings directly online, or submit a request without online payment?"
            ),
            "Single choice",
            [
                "Complete and pay directly online",
                "Submit a request without online payment",
                "Not sure yet",
                "Other",
            ],
        )

    if not _has_meaningful_fallback_content(clean_stmt):
        return (None, "Long text", None)

    if "splitting" in lower_reason or "both functional" in lower_reason:
        return (
            _ensure_question_mark(
                f'For "{subject}", what specific workflow steps or measurable criteria should apply?'
            ),
            "Long text",
            None,
        )

    return (
        _ensure_question_mark(
            f'For "{subject}", what exact user workflow, rules, or expected outcome should the system handle?'
        ),
        "Long text",
        None,
    )


def _question_tokens(text: str) -> set[str]:
    stop = {"the", "a", "an", "to", "for", "of", "and", "or", "in", "on", "is", "are", "you", "your", "would", "like", "could", "what", "how", "should", "do", "does"}
    return {t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in stop}


def generate_clarification_questions(
    classified: dict[str, Any] | None = None,
    validated: dict[str, Any] | None = None,
    missing_info: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Generate editable clarification questions from unclear, review, and missing items.

    Skips requirements that are already clearly supported and understood, avoids
    duplicate questions, and preserves traceability to requirement IDs and missing
    information categories.
    """
    questions: list[dict[str, Any]] = []
    seen_questions: set[str] = set()
    seen_token_sets: list[set[str]] = []
    seen_req_ids: set[str] = set()

    context_parts: list[str] = []
    for src_dict in (classified, validated):
        if isinstance(src_dict, dict) and src_dict.get("original_text"):
            orig_text = str(src_dict["original_text"])
            context_parts.append(orig_text)
            for rec in preprocess_description(orig_text).get("sentence_records") or []:
                if isinstance(rec, dict) and rec.get("normalized_sentence"):
                    context_parts.append(str(rec["normalized_sentence"]))
    if validated:
        for item in validated.get("validated_requirements") or []:
            if isinstance(item, dict) and item.get("statement"):
                context_parts.append(str(item["statement"]))
    if classified:
        for item in classified.get("classified_requirements") or []:
            if isinstance(item, dict) and item.get("statement"):
                context_parts.append(str(item["statement"]))
    full_context = "\n".join(context_parts)
    payment_specified = bool(_PAYMENT_METHOD_SPECIFIED_PATTERN.search(full_context))
    delivery_sla_specified = bool(_DELIVERY_SLA_SPECIFIED.search(full_context))
    design_cues_specified = bool(_CONCRETE_UI_STYLE_PATTERN.search(full_context))
    retail_context = bool(_RETAIL_CONTEXT_PATTERN.search(full_context))
    has_ui_ux_req = any(
        isinstance(item, dict) and item.get("category") == "UI/UX"
        for src in (validated, classified)
        if isinstance(src, dict)
        for item in (src.get("validated_requirements") or src.get("classified_requirements") or [])
    )

    retracted_features: list[str] = list((missing_info or {}).get("retracted_features") or [])

    def _matches_retracted(text: str) -> bool:
        if not retracted_features or not text:
            return False
        lower = text.lower()
        return any(
            feat and len(feat.strip()) >= 3 and re.search(rf"\b{re.escape(feat.strip().lower())}\b", lower)
            for feat in retracted_features
        )

    # Resolve Priority 1 contradictions & conditional dependencies before generic rules
    contradictions: list[dict[str, Any]] = list((missing_info or {}).get("contradictions") or [])
    conditional_dependencies: list[dict[str, Any]] = list(
        (missing_info or {}).get("conditional_dependencies") or []
    )
    if not contradictions:
        sentence_items: list[dict[str, str]] = []
        for src_dict in (validated, classified):
            if isinstance(src_dict, dict) and src_dict.get("original_text"):
                for rec in preprocess_description(str(src_dict["original_text"])).get("sentence_records") or []:
                    if isinstance(rec, dict):
                        txt = str(rec.get("normalized_sentence") or rec.get("original_sentence") or "").strip()
                        if txt:
                            sentence_items.append(
                                {
                                    "text": txt,
                                    "source_sentence": str(rec.get("original_sentence") or txt),
                                }
                            )
                if sentence_items:
                    break
        req_items = (
            (validated or {}).get("validated_requirements")
            or (classified or {}).get("classified_requirements")
            or []
        )
        if sentence_items or req_items:
            contradictions = detect_contradictions(sentence_items or req_items, retracted_features)
    if not conditional_dependencies:
        norm_sents: list[str] = []
        for src_dict in (validated, classified):
            if isinstance(src_dict, dict) and src_dict.get("original_text"):
                for rec in preprocess_description(str(src_dict["original_text"])).get("sentence_records") or []:
                    if isinstance(rec, dict) and rec.get("normalized_sentence"):
                        norm_sents.append(str(rec["normalized_sentence"]))
        if norm_sents:
            conditional_dependencies = detect_conditional_dependencies(
                norm_sents, retracted_features
            )

    named_roles: list[str] = list((missing_info or {}).get("named_roles") or [])
    if not named_roles and full_context:
        named_roles = detect_named_roles(full_context)

    def _add_question(
        question_text: str,
        related_requirement_id: str | None,
        related_category: str | None,
        reason: str,
        field_type: str = "Short text",
        options: list[str] | None = None,
        priority_override: str | None = None,
    ) -> None:
        formatted = _ensure_question_mark(question_text)
        if _matches_retracted(formatted) and related_category not in {
            "Conflicting requirements",
            "Conditional dependency",
        }:
            return
        norm = _normalize_question(formatted)
        if not norm or norm in seen_questions:
            return
        q_tokens = _question_tokens(formatted)
        if q_tokens and any(
            len(q_tokens & prev) / max(len(q_tokens), len(prev)) >= 0.8
            for prev in seen_token_sets
        ):
            return
        if related_requirement_id and related_requirement_id in seen_req_ids:
            return

        seen_questions.add(norm)
        if q_tokens:
            seen_token_sets.append(q_tokens)
        if related_requirement_id:
            seen_req_ids.add(related_requirement_id)

        questions.append(
            {
                "id": f"Q-{len(questions) + 1:03d}",
                "question": formatted,
                "related_requirement_id": related_requirement_id,
                "related_category": related_category,
                "reason": reason,
                "field_type": field_type,
                "options": options,
                "priority": priority_override or infer_question_priority(
                    formatted, reason, related_category
                ),
                "status": "pending",
                "editable": True,
            }
        )

    # 0. Priority 1: Contradictions and conditional/pending dependencies
    covered_conflict_topics: set[str] = set()
    covered_conflict_sources_lower: list[str] = []
    for conflict in contradictions:
        q_text = str(conflict.get("question") or "").strip()
        if not q_text:
            continue
        topic = str(conflict.get("topic") or "").lower()
        if topic:
            covered_conflict_topics.add(topic)
        for cs in conflict.get("covered_sources") or []:
            cs_norm = re.sub(r"\s+", " ", str(cs or "")).strip().lower()
            if cs_norm:
                covered_conflict_sources_lower.append(cs_norm)
        _add_question(
            question_text=q_text,
            related_requirement_id=None,
            related_category="Conflicting requirements",
            reason=str(conflict.get("reason") or "Brief contains conflicting statements."),
            field_type=str(conflict.get("field_type") or "Single choice"),
            options=conflict.get("options"),
            priority_override="High",
        )

    conditional_sources_lower: list[str] = []
    for dep in conditional_dependencies:
        q_text = str(dep.get("question") or "").strip()
        if not q_text:
            continue
        src = str(dep.get("source_sentence") or "").strip().lower()
        if src:
            conditional_sources_lower.append(src)
        _add_question(
            question_text=q_text,
            related_requirement_id=None,
            related_category="Conditional dependency",
            reason=str(dep.get("reason") or "Conditional approval or fallback must be locked for v1."),
            field_type=str(dep.get("field_type") or "Single choice"),
            options=dep.get("options"),
            priority_override="High",
        )

    def _is_covered_by_priority1(statement: str, source_sentence: str, reason_text: str) -> bool:
        if _matches_retracted(statement) or _matches_retracted(source_sentence):
            return True
        stmt_norm = re.sub(r"\s+", " ", statement).strip().rstrip(".!?").lower()
        src_norm = re.sub(r"\s+", " ", source_sentence).strip().lower()
        for cond_src in conditional_sources_lower:
            if (stmt_norm and stmt_norm in cond_src) or (src_norm and (src_norm in cond_src or cond_src in src_norm)):
                return True
        for cs in covered_conflict_sources_lower:
            if (stmt_norm and stmt_norm in cs) or (src_norm and (src_norm in cs or cs in src_norm)):
                return True
        if covered_conflict_topics:
            stmt_l = statement.lower()
            reason_l = reason_text.lower()
            if "offline support" in covered_conflict_topics and (
                "offline" in stmt_l
                or "local caching" in stmt_l
                or "no internet" in stmt_l
                or "cellular signal" in stmt_l
                or "offline" in reason_l
            ):
                return True
            if "conflict" in reason_l:
                if "user login" in covered_conflict_topics and ("login" in reason_l or "access" in reason_l):
                    return True
                if "payments" in covered_conflict_topics and "payment" in reason_l:
                    return True
        return False

    # 1. Process validated requirements (Needs Review or Unclear)
    if validated:
        for item in validated.get("validated_requirements") or []:
            if not isinstance(item, dict):
                continue
            status = item.get("status", "")
            category = item.get("category", "")
            if status == "Supported" and category != "Unclear":
                continue
            if status != "Needs Review" and category != "Unclear":
                continue
            if item.get("is_deferred") and not item.get("is_uncertain"):
                continue

            req_id = item.get("id") or None
            statement = item.get("statement", "")
            source_sentence = str(item.get("source_sentence") or "")
            reason = item.get("explanation") or "Requirement needs clarification."
            if not isinstance(statement, str) or not statement.strip():
                continue

            if _is_covered_by_priority1(statement, source_sentence, reason):
                continue

            is_pure_deferred = (
                (bool(item.get("is_deferred")) and not bool(item.get("is_uncertain")))
                or statement.strip().lower().startswith("deferred scope (not confirmed for initial release):")
                or "deferred for later (not confirmed for initial scope)" in reason.lower()
            )
            if is_pure_deferred:
                continue

            if (design_cues_specified or has_ui_ux_req) and _VAGUE_VISUAL_PATTERN.search(statement) and not _SPEED_PATTERN.search(statement) and not _TECH_JARGON_IN_STMT.search(statement):
                continue

            q_text, q_field_type, q_options = _build_requirement_question(
                statement,
                reason,
                payment_specified=payment_specified,
                delivery_sla_specified=delivery_sla_specified,
                design_cues_specified=design_cues_specified,
                has_ui_ux_req=has_ui_ux_req,
                retail_context=retail_context,
            )
            if not q_text:
                continue
            _add_question(
                question_text=q_text,
                related_requirement_id=req_id,
                related_category=None,
                reason=reason,
                field_type=q_field_type,
                options=q_options,
            )

    # 2. Process classified requirements (Unclear items not already covered by validated)
    if classified:
        for item in classified.get("classified_requirements") or []:
            if not isinstance(item, dict):
                continue
            if item.get("category") != "Unclear":
                continue

            req_id = item.get("id") or None
            statement = item.get("statement", "")
            source_sentence = str(item.get("source_sentence") or "")
            reason = item.get("reason") or "Requirement is unclear and needs clarification."
            if not isinstance(statement, str) or not statement.strip():
                continue

            if _is_covered_by_priority1(statement, source_sentence, reason):
                continue

            if (design_cues_specified or has_ui_ux_req) and _VAGUE_VISUAL_PATTERN.search(statement) and not _SPEED_PATTERN.search(statement) and not _TECH_JARGON_IN_STMT.search(statement):
                continue

            q_text, q_field_type, q_options = _build_requirement_question(
                statement,
                reason,
                payment_specified=payment_specified,
                delivery_sla_specified=delivery_sla_specified,
                design_cues_specified=design_cues_specified,
                has_ui_ux_req=has_ui_ux_req,
                retail_context=retail_context,
            )
            if not q_text:
                continue
            _add_question(
                question_text=q_text,
                related_requirement_id=req_id,
                related_category=None,
                reason=reason,
                field_type=q_field_type,
                options=q_options,
            )

    # 3. Process missing information items
    if missing_info:
        orig_text_lower = str(missing_info.get("original_text") or "").lower()
        has_upload_context = bool(
            re.search(
                r"\b(?:upload|files?|images?|photos?|videos?|assignments?|submissions?|documents?|pdfs?|attachments?)\b",
                orig_text_lower,
            )
        )
        has_catalog_pricing_context = bool(
            re.search(
                r"\b(?:prices?|pricing|menu|catalog|products?|store|shop|blog|portfolio|content)\b",
                orig_text_lower,
            )
        )
        has_order_context = bool(
            re.search(r"\b(?:orders?|book|booking|reserve|appointments?|ecommerce|e-?commerce|store|shop)\b", orig_text_lower)
        )
        missing_items = [
            item for item in (missing_info.get("missing_information") or []) if isinstance(item, dict)
        ]
        missing_cats = {item.get("category") for item in missing_items}
        has_domain_data_model = bool(
            missing_cats & {"Attendance workflow", "Marks access", "Student management"}
        )

        for item in missing_items:
            suggested_question = item.get("suggested_question", "")
            category = item.get("category") or None
            # When a domain-specific Dashboard access question is present, or 2+ named roles already
            # ask role-specific sign-in & permissions, skip redundant generic "Anyone visiting" auth.
            if category == "Authentication" and (
                "Dashboard access" in missing_cats
                or (len(named_roles) >= 2 and "User roles and permissions" in missing_cats)
            ):
                continue
            if category == "User roles and permissions" and "Dashboard access" in missing_cats and "Student management" in missing_cats:
                continue
            # Avoid e-commerce order-update question when Notification types is present or no order/booking context exists
            if category == "Notifications" and (
                "Notification types" in missing_cats or not has_order_context
            ):
                continue
            # Avoid generic file-upload question when domain-specific data workflows cover storage and no uploads were mentioned
            if category == "Data storage" and has_domain_data_model and not has_upload_context:
                continue
            # Avoid e-commerce item/price CMS question when Student management covers admin updates and no catalog/content is present
            if category == "Maintenance" and "Student management" in missing_cats and not has_catalog_pricing_context:
                continue
            # Avoid generic hosting/domain question during initial functional clarification for education portals
            # when multiple domain-specific functional decisions are already queued and hosting wasn't mentioned.
            if category == "Deployment" and has_domain_data_model and not re.search(r"\b(?:domain|hosting|deploy|server)\b", orig_text_lower):
                continue
            # Avoid generic simultaneous-user question for education portals unless traffic/scale/performance is mentioned
            if category == "Performance" and has_domain_data_model and not re.search(r"\b(?:traffic|concurrent|simultaneous|scale|scalable|real-?time|fast|speed|performance)\b", orig_text_lower):
                continue
            reason = item.get("reason") or "Important project detail is missing."
            if not isinstance(suggested_question, str) or not suggested_question.strip():
                continue

            _add_question(
                question_text=suggested_question,
                related_requirement_id=None,
                related_category=category,
                reason=reason,
                field_type=item.get("field_type") or "Short text",
                options=item.get("options"),
                priority_override=item.get("priority"),
            )

    return {
        "questions": questions,
        "total_questions": len(questions),
    }
