import re
from typing import Any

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
    "Payment requirements",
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
    r"\b(?:update|edit|manage|change)\b.*\b(?:menu|catalog|products?|items?|prices?|content|pages?|listings?)\b",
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


def _build_requirement_question(
    statement: str,
    reason: str,
) -> tuple[str, str, list[str] | None]:
    """Create a specific, non-technical clarification question for an unclear requirement.

    Returns (question_text, field_type, options) without parroting the raw brief.
    """
    clean_stmt = statement.strip().rstrip(".!?")
    lower_reason = reason.lower()

    if "conflicts" in lower_reason:
        return (
            _ensure_question_mark(
                "We noticed conflicting rules in your brief—which behavior should apply?"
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
                "Do you have existing tools, accounts, or hosting you want us to connect with, or should we set those up for you?"
            ),
            "Single choice",
            [
                "We already have them",
                "Please set them up for us",
                "Not sure yet",
                "Other",
            ],
        )

    if _VAGUE_VISUAL_PATTERN.search(clean_stmt):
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

    if _CONTENT_UPDATE_PATTERN.search(clean_stmt):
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

    if _SPEED_PATTERN.search(clean_stmt):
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

    if _ORDER_FLOW_PATTERN.search(clean_stmt):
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

    if "splitting" in lower_reason or "both functional" in lower_reason:
        return (
            _ensure_question_mark(
                "What specific steps or outcome should happen when users use this feature?"
            ),
            "Long text",
            None,
        )

    return (
        _ensure_question_mark(
            "Could you share the specific outcome or user workflow you expect here?"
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

    def _add_question(
        question_text: str,
        related_requirement_id: str | None,
        related_category: str | None,
        reason: str,
        field_type: str = "Short text",
        options: list[str] | None = None,
    ) -> None:
        formatted = _ensure_question_mark(question_text)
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
                "priority": infer_question_priority(
                    formatted, reason, related_category
                ),
                "status": "pending",
                "editable": True,
            }
        )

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
            reason = item.get("explanation") or "Requirement needs clarification."
            if not isinstance(statement, str) or not statement.strip():
                continue

            is_pure_deferred = (
                (bool(item.get("is_deferred")) and not bool(item.get("is_uncertain")))
                or statement.strip().lower().startswith("deferred scope (not confirmed for initial release):")
                or "deferred for later (not confirmed for initial scope)" in reason.lower()
            )
            if is_pure_deferred:
                continue

            q_text, q_field_type, q_options = _build_requirement_question(statement, reason)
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
            reason = item.get("reason") or "Requirement is unclear and needs clarification."
            if not isinstance(statement, str) or not statement.strip():
                continue

            q_text, q_field_type, q_options = _build_requirement_question(statement, reason)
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
            # When a domain-specific Dashboard access question is present, it already
            # covers who can access the portal/dashboard without asking a redundant generic question.
            if category == "Authentication" and "Dashboard access" in missing_cats:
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
            )

    return {
        "questions": questions,
        "total_questions": len(questions),
    }
