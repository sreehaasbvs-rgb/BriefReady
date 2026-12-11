import re
from typing import Any

_CLAUSE_SPLIT_PATTERN = re.compile(
    r"\s*;\s*"
    r"|,\s+and\s+(?=(?:the|a|an|users?|admins?|administrators?|clients?|customers?|system|app|application|platform|it|they|we|you)\b)",
    re.IGNORECASE,
)


_BULLET_PREFIX_PATTERN = re.compile(r"^\s*(?:[-*•]+|\d+[.)])\s+")


def _split_clauses(sentence: str) -> list[str]:
    """Split a compound sentence into individual requirement clauses when safe."""
    parts = _CLAUSE_SPLIT_PATTERN.split(sentence)
    cleaned: list[str] = []
    for part in parts:
        item = _BULLET_PREFIX_PATTERN.sub("", part.strip().rstrip(",").strip())
        if item:
            cleaned.append(item)
    return cleaned


def _normalize_for_dedup(statement: str) -> str:
    """Normalize a statement for duplicate detection without altering stored text."""
    return re.sub(r"\s+", " ", statement).strip().rstrip(".!?").lower()


def extract_requirements(preprocessed: dict[str, Any] | None) -> dict[str, Any]:
    """Extract structured requirement statements from a preprocessed description.

    Uses a rule-based baseline that preserves original meaning, negations, and
    the full source sentence as supporting evidence for each requirement.
    """
    if not preprocessed:
        return {
            "original_text": "",
            "requirements": [],
            "total_requirements": 0,
        }

    original_text = preprocessed.get("original_text", "")
    sentences = preprocessed.get("sentences") or []

    requirements: list[dict[str, str]] = []
    seen_statements: set[str] = set()

    for sentence in sentences:
        if not isinstance(sentence, str) or not sentence.strip():
            continue

        for clause in _split_clauses(sentence):
            dedup_key = _normalize_for_dedup(clause)
            if not dedup_key or dedup_key in seen_statements:
                continue

            seen_statements.add(dedup_key)
            req_id = f"REQ-{len(requirements) + 1:03d}"
            requirements.append(
                {
                    "id": req_id,
                    "statement": clause,
                    "source_sentence": sentence,
                }
            )

    return {
        "original_text": original_text,
        "requirements": requirements,
        "total_requirements": len(requirements),
    }
