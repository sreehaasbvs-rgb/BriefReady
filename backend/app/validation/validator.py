import re
from typing import Any

from app.nlp.multilingual import has_regional_negation
from app.nlp.preprocessing import preprocess_description

_NEGATION_PATTERN = re.compile(
    r"\b(?:not|no|never|cannot|can't|won't|shouldn't|mustn't|without)\b",
    re.IGNORECASE,
)

_AMBIGUITY_PATTERN = re.compile(
    r"\b(?:maybe|possibly|probably|might|etc|tbd|some|various|nice|good|better|modern|attractive|seamless|user-?friendly|intuitive|asap|stuff|things)\b",
    re.IGNORECASE,
)

_NO_AUTH_CONFLICT_PATTERN = re.compile(
    r"\b(?:without\s+(?:creating\s+an\s+account|login|logging\s+in|registering)|no\s+login|guest\s+checkout)\b",
    re.IGNORECASE,
)
_REQ_AUTH_CONFLICT_PATTERN = re.compile(
    r"\b(?:must\s+(?:register|log\s*in|sign\s*up)|restricted\s+to\s+registered|members\s+only)\b",
    re.IGNORECASE,
)
_NO_PAYMENT_CONFLICT_PATTERN = re.compile(
    r"\b(?:no\s+payments?|completely\s+free|free\s+community)\b",
    re.IGNORECASE,
)
_REQ_PAYMENT_CONFLICT_PATTERN = re.compile(
    r"\b(?:must\s+pay|pay\s+via\s+checkout|accept\s+(?:online\s+)?payments?)\b",
    re.IGNORECASE,
)
_NO_OFFLINE_CONFLICT_PATTERN = re.compile(
    r"\b(?:skip|disable|no|without|avoid|drop|omit)\s+"
    r"(?:offline(?:\s+(?:storage|mode|support|caching|sync|queuing))?|local\s+caching)\b",
    re.IGNORECASE,
)
_REQ_OFFLINE_CONFLICT_PATTERN = re.compile(
    r"\b(?:zero\s+(?:cellular\s+)?signal|no\s+internet(?:\s+connection)?|"
    r"offline\s+(?:support|mode|queuing|queue|storage|sync)|"
    r"work\s+offline|when\s+there\s+is\s+no\s+internet)\b",
    re.IGNORECASE,
)

_TOKEN_PATTERN = re.compile(r"[a-z0-9]+", re.IGNORECASE)


def _normalize_text(text: str) -> str:
    """Normalize text using existing preprocessing without altering stored values."""
    cleaned = preprocess_description(text).get("cleaned_text", "")
    return re.sub(r"\s+", " ", cleaned).strip().lower()


def _content_tokens(text: str) -> set[str]:
    """Extract lowercase alphanumeric tokens for overlap comparison."""
    return set(_TOKEN_PATTERN.findall(text.lower()))


def _has_negation_mismatch(statement: str, evidence: str) -> bool:
    """Return True when statement and evidence differ in negation terms."""
    stmt_negations = {m.lower() for m in _NEGATION_PATTERN.findall(statement)}
    evid_negations = {m.lower() for m in _NEGATION_PATTERN.findall(evidence)}
    return stmt_negations != evid_negations


def _validate_single_requirement(
    normalized_description: str,
    statement: str,
    category: str,
    source_sentence: str,
    *,
    is_translated: bool = False,
    is_deferred: bool = False,
    is_uncertain: bool = False,
    language: str = "en",
) -> tuple[str, str]:
    """Validate one requirement against its evidence and the original description."""
    if not normalized_description:
        return (
            "Unsupported",
            "Original project description is empty and cannot support this requirement.",
        )

    if not source_sentence or not source_sentence.strip():
        return (
            "Unsupported",
            "No supporting source sentence was provided for this requirement.",
        )

    normalized_evidence = _normalize_text(source_sentence)
    if not normalized_evidence or normalized_evidence not in normalized_description:
        return (
            "Unsupported",
            "Supporting source sentence was not found in the original project description.",
        )

    if is_deferred and is_uncertain:
        return (
            "Needs Review",
            "Client indicated these specific details are undecided and require clarification.",
        )

    if is_deferred:
        return (
            "Needs Review",
            "Client indicated this feature is deferred for later (not confirmed for initial scope).",
        )

    if is_translated:
        stmt_has_neg = bool(_NEGATION_PATTERN.search(statement))
        base_lang = language.split("-")[0]
        scoped_codes = [base_lang] if base_lang not in {"en", "mixed"} else None
        src_has_neg = bool(
            _NEGATION_PATTERN.search(source_sentence)
            or has_regional_negation(source_sentence, scoped_codes)
        )
        if stmt_has_neg != src_has_neg:
            return (
                "Unsupported",
                "Requirement negation conflicts with the supporting source sentence.",
            )
        if is_uncertain or category == "Unclear" or _AMBIGUITY_PATTERN.search(statement):
            return (
                "Needs Review",
                f"Normalized from {language} message; interpretation is uncertain and requires review (original text preserved in evidence).",
            )
        return (
            "Supported",
            f"Normalized from {language} client message; original quote preserved in evidence (translated text is not an exact client quotation).",
        )

    if _has_negation_mismatch(statement, source_sentence):
        return (
            "Unsupported",
            "Requirement negation conflicts with the supporting source sentence.",
        )

    normalized_statement = _normalize_text(statement)
    is_direct_match = normalized_statement in normalized_evidence

    stmt_tokens = _content_tokens(normalized_statement)
    evid_tokens = _content_tokens(normalized_evidence)
    all_tokens_in_evidence = bool(stmt_tokens) and stmt_tokens.issubset(evid_tokens)

    if is_direct_match or all_tokens_in_evidence:
        if category == "Unclear" or _AMBIGUITY_PATTERN.search(statement):
            return (
                "Needs Review",
                "Evidence exists in the original description, but the requirement is ambiguous or unclear and needs review.",
            )
        return (
            "Supported",
            "Requirement is directly supported by its source sentence in the original description.",
        )

    if stmt_tokens and evid_tokens:
        overlap_ratio = len(stmt_tokens & evid_tokens) / len(stmt_tokens)
        if overlap_ratio >= 0.5:
            return (
                "Needs Review",
                "Requirement partially matches the source sentence and needs manual review.",
            )

    return (
        "Unsupported",
        "Requirement is not established by the provided source sentence.",
    )


def validate_requirements(
    original_description: str | None,
    classified: dict[str, Any] | None,
) -> dict[str, Any]:
    """Validate classified requirements against the original project description.

    Preserves requirement IDs, original statements, categories, and supporting
    evidence while assigning a status of Supported, Unsupported, or Needs Review.
    """
    safe_description = original_description or ""
    if not classified:
        return {
            "original_text": safe_description,
            "validated_requirements": [],
            "total_requirements": 0,
        }

    items = classified.get("classified_requirements") or []
    normalized_description = _normalize_text(safe_description)

    validated: list[dict[str, str]] = []
    for item in items:
        if not isinstance(item, dict):
            continue

        req_id = item.get("id", "")
        statement = item.get("statement", "")
        category = item.get("category", "")
        source_sentence = item.get("source_sentence", "")

        if not isinstance(statement, str) or not statement.strip():
            continue

        status, explanation = _validate_single_requirement(
            normalized_description=normalized_description,
            statement=statement,
            category=category,
            source_sentence=source_sentence,
            is_translated=bool(item.get("is_translated")),
            is_deferred=bool(item.get("is_deferred")),
            is_uncertain=bool(item.get("is_uncertain")),
            language=str(item.get("language") or "en"),
        )

        validated.append(
            {
                "id": req_id,
                "statement": statement,
                "category": category,
                "source_sentence": source_sentence,
                "status": status,
                "explanation": explanation,
            }
        )

    # Detect direct scope contradictions across requirements in the same brief
    has_no_auth = any(_NO_AUTH_CONFLICT_PATTERN.search(v["statement"]) for v in validated)
    has_req_auth = any(_REQ_AUTH_CONFLICT_PATTERN.search(v["statement"]) for v in validated)
    has_no_pay = any(_NO_PAYMENT_CONFLICT_PATTERN.search(v["statement"]) for v in validated)
    has_req_pay = any(_REQ_PAYMENT_CONFLICT_PATTERN.search(v["statement"]) for v in validated)

    if has_no_auth and has_req_auth:
        for item in validated:
            if _NO_AUTH_CONFLICT_PATTERN.search(item["statement"]) or _REQ_AUTH_CONFLICT_PATTERN.search(item["statement"]):
                item["status"] = "Needs Review"
                item["explanation"] = (
                    "Requirement conflicts with another access/authentication statement in the brief and requires client clarification."
                )

    if has_no_pay and has_req_pay:
        for item in validated:
            if _NO_PAYMENT_CONFLICT_PATTERN.search(item["statement"]) or _REQ_PAYMENT_CONFLICT_PATTERN.search(item["statement"]):
                item["status"] = "Needs Review"
                item["explanation"] = (
                    "Requirement conflicts with another payment statement in the brief and requires client clarification."
                )

    has_no_offline = any(_NO_OFFLINE_CONFLICT_PATTERN.search(v["statement"]) for v in validated)
    has_req_offline = any(_REQ_OFFLINE_CONFLICT_PATTERN.search(v["statement"]) for v in validated)
    if has_no_offline and has_req_offline:
        for item in validated:
            if _NO_OFFLINE_CONFLICT_PATTERN.search(item["statement"]) or _REQ_OFFLINE_CONFLICT_PATTERN.search(item["statement"]):
                item["status"] = "Needs Review"
                item["explanation"] = (
                    "Requirement conflicts with another offline/connectivity statement in the brief and requires client clarification."
                )

    return {
        "original_text": safe_description,
        "validated_requirements": validated,
        "total_requirements": len(validated),
    }
