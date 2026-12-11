import re
from typing import Any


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


def _build_requirement_question(statement: str, reason: str) -> str:
    """Create a simple, non-technical clarification question for an unclear requirement."""
    clean_stmt = statement.strip().rstrip(".!?")
    lower_reason = reason.lower()

    if _TECH_JARGON_IN_STMT.search(clean_stmt):
        return _ensure_question_mark(
            "Regarding your hosting or technical preferences, could you confirm how you would like this set up"
        )

    if "splitting" in lower_reason or "both functional" in lower_reason:
        question = (
            f"Regarding '{clean_stmt}', what specific behavior do you expect "
            "from this feature?"
        )
    elif "conflicts" in lower_reason:
        question = (
            f"Regarding '{clean_stmt}', could you clarify which rule should apply?"
        )
    elif "partially matches" in lower_reason:
        question = f"Could you confirm what you need for '{clean_stmt}'?"
    else:
        question = (
            f"Regarding '{clean_stmt}', could you describe what you would like "
            "this part to look like or do?"
        )
    return _ensure_question_mark(question)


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

            req_id = item.get("id") or None
            statement = item.get("statement", "")
            reason = item.get("explanation") or "Requirement needs clarification."
            if not isinstance(statement, str) or not statement.strip():
                continue

            _add_question(
                question_text=_build_requirement_question(statement, reason),
                related_requirement_id=req_id,
                related_category=None,
                reason=reason,
                field_type="Long text",
                options=None,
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

            _add_question(
                question_text=_build_requirement_question(statement, reason),
                related_requirement_id=req_id,
                related_category=None,
                reason=reason,
                field_type="Long text",
                options=None,
            )

    # 3. Process missing information items
    if missing_info:
        for item in missing_info.get("missing_information") or []:
            if not isinstance(item, dict):
                continue
            suggested_question = item.get("suggested_question", "")
            category = item.get("category") or None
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
