import re
from typing import Any

from app.forms.response_service import is_decisive_v1_baseline_choice
from app.nlp.multilingual import (
    _DEFER_RE,
    _UNCERTAIN_MODIFIER_RE,
    normalize_regional_sentence,
)
from app.validation.validator import (
    _AMBIGUITY_PATTERN,
    _NO_AUTH_CONFLICT_PATTERN,
    _NO_PAYMENT_CONFLICT_PATTERN,
    _REQ_AUTH_CONFLICT_PATTERN,
    _REQ_PAYMENT_CONFLICT_PATTERN,
)

_EXPLICIT_EVASIVE_RE = re.compile(
    r"\b(?:"
    r"not\s+sure(?:\s+yet)?|unsure|tbd|to\s+be\s+decided|idk|don'?t\s+know|do\s+not\s+know|"
    r"no\s+idea|no\s+comment|can'?t\s+say|cannot\s+say|hard\s+to\s+say|"
    r"we(?:'ll|\s+will)\s+see|let\s+you\s+know|get\s+back\s+to\s+you|tell\s+you\s+later|"
    r"ask\s+(?:my|our|the)\s+\w+|check\s+with\s+(?:my|our|the)\s+\w+|talk\s+to\s+(?:my|our|the)\s+\w+|"
    r"discuss\s+with\s+(?:my|our|the)\s+\w+|up\s+to\s+you|you\s+decide|whatever\s+(?:works|you\s+think)|"
    r"doesn'?t\s+matter|does\s+not\s+matter|anything\s+is\s+fine|skip(?:\s+this)?|pass|n/?a|unknown"
    r")\b",
    re.IGNORECASE,
)

_ENGLISH_DEFER_RE = re.compile(
    r"\b(?:"
    r"later|after\s+launch|post-?launch|next\s+(?:month|quarter|year|phase|release|version)|"
    r"future\s+(?:phase|release|version|update)|in\s+(?:the\s+)?future|v2|phase\s*2|"
    r"skip\s+for\s+now|hold\s+off|defer(?:red)?|postpone(?:d)?|maybe\s+later|add\s+(?:it\s+)?later"
    r")\b",
    re.IGNORECASE,
)

_CONDITIONAL_RE = re.compile(
    r"\b(?:"
    r"only\s+if|provided\s+(?:that)?|assuming\s+(?:that)?|subject\s+to|depending\s+on|depends\s+on|"
    r"as\s+long\s+as|unless|if\s+(?:it|we|you|they|the|budget|cost|price|timeline|time|there|possible)|"
    r"agar|ayithe"
    r")\b",
    re.IGNORECASE,
)

_PARTIAL_APPROVAL_RE = re.compile(
    r"(?:"
    r"\bonly\s+.+?\s+for\s+now\b|"
    r"\b(?:just|only)\s+.+?,\s*(?:no|not|skip|without|exclude)\s+|"
    r"\b.+?\s+but\s+(?:not|no|skip|without|later)\s+|"
    r"\bpartly\b|\bpartially\b|\bsome\s+of\s+(?:it|them|those)\b|"
    r"\bnot\s+all\b"
    r")",
    re.IGNORECASE,
)

_CONCRETE_DETAIL_HINT_RE = re.compile(
    r"\b(?:"
    r"upi|card|cash|stripe|paypal|razorpay|net\s*banking|cod|whatsapp|email|sms|"
    r"admin|customer|user|staff|member|guest|role|login|password|otp|oauth|google|"
    r"warm|cool|dark|light|minimal|minimalist|pastel|red|blue|green|teal|coral|cream|ivory|black|white|gold|color|colour|palette|"
    r"week|weeks|month|months|day|days|hours?|rupees?|rs|inr|usd|\$|₹|\d+|"
    r"aws|vercel|netlify|hostinger|godaddy|namecheap|cloud|domain|hosting|mobile|desktop|"
    r"pdf|image|photo|video|csv|excel|menu|order|cart|booking|calendar|dashboard"
    r")\b",
    re.IGNORECASE,
)

_ADMIN_REQ_RE = re.compile(r"\b(?:admin\s+dashboard|manage\s+(?:menu|items?|prices?|orders?|content)|self-service)\b", re.IGNORECASE)
_ADMIN_NEG_RE = re.compile(r"\b(?:no\s+admin|without\s+admin|don'?t\s+need\s+admin|do\s+not\s+need\s+admin)\b", re.IGNORECASE)
_ORDER_REQ_RE = re.compile(r"\b(?:order\s+food|online\s+ordering|place\s+orders?|checkout|cart)\b", re.IGNORECASE)
_ORDER_NEG_RE = re.compile(r"\b(?:no\s+online\s+order(?:ing)?|only\s+display|menu\s+only|informational\s+only|brochure\s+only)\b", re.IGNORECASE)


def _extract_condition_text(answer: str) -> str | None:
    match = _CONDITIONAL_RE.search(answer)
    if not match:
        return None
    snippet = answer[match.start():].strip().rstrip(".")
    return snippet or None


def _split_partial_parts(answer: str) -> tuple[str | None, str | None]:
    m = re.search(r"^(.*?)(?:,\s*(?:no|not|skip|without|but\s+(?:not|no|skip|later))\s+|\s+but\s+(?:not|no|skip|later)\s+)(.+)$", answer, re.IGNORECASE)
    if m:
        return m.group(1).strip(" ,."), m.group(2).strip(" ,.")
    m_now = re.search(r"^(?:only|just)\s+(.+?)\s+for\s+now\b", answer, re.IGNORECASE)
    if m_now:
        return m_now.group(1).strip(" ,."), "remaining options deferred"
    return None, None


def _detect_contradiction(
    answer_text: str,
    question_text: str,
    original_description: str,
    existing_requirements: list[str] | None = None,
    prior_answers: list[str] | None = None,
) -> str | None:
    """Detect direct polarity/scope contradictions between a client reply and prior statements."""
    corpus_parts = [original_description or ""]
    if existing_requirements:
        corpus_parts.extend(existing_requirements)
    if prior_answers:
        corpus_parts.extend(prior_answers)
    prior_corpus = "\n".join(p for p in corpus_parts if p)

    ans_lower = answer_text.strip().lower()
    q_lower = question_text.strip().lower()

    # Handle explicit "No" to a feature already explicitly requested in the brief
    effective_ans = answer_text
    if ans_lower in {"no", "no."}:
        if any(k in q_lower for k in ("login", "account", "register", "authentication")):
            effective_ans = "no login"
        elif any(k in q_lower for k in ("pay", "payment", "checkout")):
            effective_ans = "no payment"
        elif any(k in q_lower for k in ("admin", "update", "manage")):
            effective_ans = "no admin"

    if (_NO_AUTH_CONFLICT_PATTERN.search(effective_ans) and _REQ_AUTH_CONFLICT_PATTERN.search(prior_corpus)) or (
        _REQ_AUTH_CONFLICT_PATTERN.search(effective_ans) and _NO_AUTH_CONFLICT_PATTERN.search(prior_corpus)
    ):
        return "Client reply contradicts earlier authentication/access requirements in the brief or prior answers."

    if (_NO_PAYMENT_CONFLICT_PATTERN.search(effective_ans) and _REQ_PAYMENT_CONFLICT_PATTERN.search(prior_corpus)) or (
        _REQ_PAYMENT_CONFLICT_PATTERN.search(effective_ans) and _NO_PAYMENT_CONFLICT_PATTERN.search(prior_corpus)
    ):
        return "Client reply contradicts earlier payment requirements in the brief or prior answers."

    if (_ADMIN_NEG_RE.search(effective_ans) and _ADMIN_REQ_RE.search(prior_corpus)) or (
        _ADMIN_REQ_RE.search(effective_ans) and _ADMIN_NEG_RE.search(prior_corpus)
    ):
        return "Client reply contradicts earlier admin/content management requirements."

    if (_ORDER_NEG_RE.search(effective_ans) and _ORDER_REQ_RE.search(prior_corpus)) or (
        _ORDER_REQ_RE.search(effective_ans) and _ORDER_NEG_RE.search(prior_corpus)
    ):
        return "Client reply contradicts earlier online ordering requirements."

    return None


def analyze_client_reply(
    question_text: str,
    raw_answer: str,
    original_description: str = "",
    existing_requirements: list[str] | None = None,
    prior_answers: list[str] | None = None,
) -> dict[str, Any]:
    """Classify a client clarification reply into confirmed, vague, evasive,
    conditional_approval, deferred, partial_approval, or contradictory.
    """
    raw = (raw_answer or "").strip()
    if not raw:
        return {
            "reply_type": "evasive",
            "is_unconditional": False,
            "is_substantive": False,
            "condition_text": None,
            "deferred_item": None,
            "approved_part": None,
            "excluded_part": None,
            "contradiction_detail": None,
            "follow_up_needed": True,
            "explanation": "Client response was empty.",
            "normalized_answer": raw,
        }

    norm_info = normalize_regional_sentence(raw)
    effective = (
        norm_info["normalized_sentence"]
        if norm_info.get("is_translated") and not norm_info.get("is_uncertain")
        else raw
    )
    cleaned = re.sub(r"^other:\s*", "", effective, flags=re.IGNORECASE).strip()

    # 0. Explicit v1 baseline resolution choices (even when phrasing mentions Phase 2 toggle or "if approved")
    if is_decisive_v1_baseline_choice(cleaned):
        return {
            "reply_type": "confirmed",
            "is_unconditional": True,
            "is_substantive": True,
            "condition_text": None,
            "deferred_item": None,
            "approved_part": cleaned,
            "excluded_part": None,
            "contradiction_detail": None,
            "follow_up_needed": False,
            "explanation": "Client locked the v1 baseline path for this conditional dependency.",
            "normalized_answer": cleaned,
        }

    # 1. Contradictory check (highest priority so conflicts are never silently confirmed; skip when answering a brief conflict itself)
    is_conflict_question = any(
        k in question_text.lower()
        for k in ("conflicting notes", "conflicting rules", "which behavior should apply", "which approach should v1 use")
    )
    contradiction = (
        None
        if is_conflict_question
        else _detect_contradiction(
            cleaned,
            question_text,
            original_description,
            existing_requirements=existing_requirements,
            prior_answers=prior_answers,
        )
    )
    if contradiction:
        return {
            "reply_type": "contradictory",
            "is_unconditional": False,
            "is_substantive": False,
            "condition_text": None,
            "deferred_item": None,
            "approved_part": None,
            "excluded_part": None,
            "contradiction_detail": contradiction,
            "follow_up_needed": True,
            "explanation": contradiction,
            "normalized_answer": cleaned,
        }

    # 2. Partial approval (e.g., "Only UPI for now, no cards" / "Admin can edit, not delete")
    if _PARTIAL_APPROVAL_RE.search(cleaned):
        approved_part, excluded_part = _split_partial_parts(cleaned)
        return {
            "reply_type": "partial_approval",
            "is_unconditional": False,
            "is_substantive": True,
            "condition_text": None,
            "deferred_item": excluded_part,
            "approved_part": approved_part or cleaned,
            "excluded_part": excluded_part,
            "contradiction_detail": None,
            "follow_up_needed": True,
            "explanation": "Client gave a partial approval; confirm excluded or deferred items before finalizing scope.",
            "normalized_answer": cleaned,
        }

    # 3. Conditional approval (e.g., "Yes, if budget stays under $500")
    if _CONDITIONAL_RE.search(cleaned):
        cond = _extract_condition_text(cleaned)
        return {
            "reply_type": "conditional_approval",
            "is_unconditional": False,
            "is_substantive": False,
            "condition_text": cond,
            "deferred_item": None,
            "approved_part": None,
            "excluded_part": None,
            "contradiction_detail": None,
            "follow_up_needed": True,
            "explanation": f"Conditional approval ({cond or 'condition stated'}); requires confirmation before treating as fixed scope.",
            "normalized_answer": cleaned,
        }

    # 4. Deferred decision (English + 22-language regional deferrals)
    if norm_info.get("is_deferred") or (_DEFER_RE and _DEFER_RE.search(raw)) or _ENGLISH_DEFER_RE.search(cleaned):
        return {
            "reply_type": "deferred",
            "is_unconditional": False,
            "is_substantive": False,
            "condition_text": None,
            "deferred_item": cleaned,
            "approved_part": None,
            "excluded_part": None,
            "contradiction_detail": None,
            "follow_up_needed": True,
            "explanation": "Client deferred this decision for later; excluded from confirmed initial scope.",
            "normalized_answer": cleaned,
        }

    # 5. Evasive / non-responsive answer
    if _EXPLICIT_EVASIVE_RE.search(cleaned) and not _CONCRETE_DETAIL_HINT_RE.search(cleaned):
        return {
            "reply_type": "evasive",
            "is_unconditional": False,
            "is_substantive": False,
            "condition_text": None,
            "deferred_item": None,
            "approved_part": None,
            "excluded_part": None,
            "contradiction_detail": None,
            "follow_up_needed": True,
            "explanation": "Client response was evasive or deferred decision-making without answering the question.",
            "normalized_answer": cleaned,
        }

    # 6. Vague / ambiguous answer without concrete actionable details
    has_uncertainty = bool(_UNCERTAIN_MODIFIER_RE.search(raw)) or bool(norm_info.get("is_uncertain"))
    has_ambiguity = bool(_AMBIGUITY_PATTERN.search(cleaned))
    has_concrete = bool(_CONCRETE_DETAIL_HINT_RE.search(cleaned)) or cleaned.lower() in {"yes", "no", "yes.", "no."}
    if (has_uncertainty or has_ambiguity) and not has_concrete:
        return {
            "reply_type": "vague",
            "is_unconditional": False,
            "is_substantive": False,
            "condition_text": None,
            "deferred_item": None,
            "approved_part": None,
            "excluded_part": None,
            "contradiction_detail": None,
            "follow_up_needed": True,
            "explanation": "Client response is vague and lacks concrete implementation details.",
            "normalized_answer": cleaned,
        }

    # 7. Confirmed unconditional response
    return {
        "reply_type": "confirmed",
        "is_unconditional": True,
        "is_substantive": True,
        "condition_text": None,
        "deferred_item": None,
        "approved_part": None,
        "excluded_part": None,
        "contradiction_detail": None,
        "follow_up_needed": False,
        "explanation": "Client provided a clear, unconditional clarification.",
        "normalized_answer": cleaned,
    }
