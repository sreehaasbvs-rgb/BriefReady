import re
from typing import Any

_CLAUSE_SPLIT_PATTERN = re.compile(
    r"\s*;\s*"
    r"|,\s+and\s+(?=(?:the|a|an|users?|admins?|administrators?|clients?|customers?|system|app|application|platform|it|they|we|you)\b)"
    r"|,\s+but\s+(?=(?:the|a|an|users?|admins?|administrators?|clients?|customers?|system|app|application|platform|it|they|we|you|i)\b)",
    re.IGNORECASE,
)

# Split coordinated verb phrases like:
# "I want customers to see our menu, know our prices and location, and order food online."
_COORDINATED_VERB_PATTERN = re.compile(
    r"\b(?:to|can|should|must|will|need\s+to|want\s+(?:customers?|users?|visitors?|clients?|students?|patients?|admins?|staff)\s+to)\s+",
    re.IGNORECASE,
)
_ACTION_VERB_START = (
    r"(?:see|view|show|display|know|browse|search|filter|order|buy|purchase|pay|"
    r"book|schedule|reserve|manage|update|edit|create|delete|upload|download|"
    r"track|send|receive|register|log\s*in|sign\s*up|checkout|share|export|import)"
)
_MULTI_ACTION_SPLIT = re.compile(
    rf",\s+(?:and\s+)?(?={_ACTION_VERB_START}\b)",
    re.IGNORECASE,
)

_BULLET_PREFIX_PATTERN = re.compile(r"^\s*(?:[-*•]+|\d+[.)])\s+")
_LEADING_CONTEXT_FILLER = re.compile(
    r"^(?:i\s+own\s+a\s+[^,]+?\s+and\s+|we\s+are\s+a\s+[^,]+?\s+and\s+)",
    re.IGNORECASE,
)
_STOP_WORDS = {
    "the", "a", "an", "to", "for", "of", "and", "or", "in", "on", "is", "are",
    "be", "should", "must", "can", "will", "would", "want", "need", "able",
    "that", "this", "it", "our", "my", "their", "with", "also", "whenever",
}


def _split_clauses(sentence: str) -> list[str]:
    """Split a compound sentence into atomic requirement clauses when safe."""
    parts = _CLAUSE_SPLIT_PATTERN.split(sentence)
    cleaned: list[str] = []
    for part in parts:
        item = _BULLET_PREFIX_PATTERN.sub("", part.strip().rstrip(",").strip())
        if not item:
            continue

        # Split coordinated verb phrases only when an action-list stem is present
        # (e.g. "I want customers to see X, know Y, and order Z"), while keeping
        # simple noun lists ("email, SMS, and push notifications") intact.
        stem_match = _COORDINATED_VERB_PATTERN.search(item)
        if stem_match and _MULTI_ACTION_SPLIT.search(item[stem_match.end():]):
            prefix = item[: stem_match.start()].strip()
            # Keep subject+modal prefix like "I want customers to" or "Users can"
            modal_match = re.match(
                r"^(.*?\b(?:to|can|should|must|will))\s+",
                item,
                re.IGNORECASE,
            )
            if modal_match:
                stem = modal_match.group(1).strip()
                rest = item[modal_match.end():].strip()
                sub_parts = _MULTI_ACTION_SPLIT.split(rest)
                if len(sub_parts) > 1:
                    for idx, sub in enumerate(sub_parts):
                        sub_clean = sub.strip().rstrip(",").strip()
                        if not sub_clean:
                            continue
                        if idx == 0:
                            cleaned.append(f"{stem} {sub_clean}")
                        else:
                            # Remove leading "and " if present
                            sub_clean = re.sub(r"^and\s+", "", sub_clean, flags=re.IGNORECASE)
                            cleaned.append(f"{stem} {sub_clean}")
                    continue

        # Split display/view object lists like "The Dashboard must display attendance, marks and timetable."
        disp_match = re.match(
            r"^(.*?\b(?:must|should|can|will)\s+(?:display|show|view))\s+(.+?)\.?$",
            item,
            re.IGNORECASE,
        )
        if disp_match and ("," in disp_match.group(2) or " and " in disp_match.group(2).lower()):
            stem = disp_match.group(1).strip()
            obj_text = disp_match.group(2).strip()
            if not re.search(r"\b(?:email|sms|whatsapp|push)\b", obj_text, re.IGNORECASE):
                obj_parts = [
                    p.strip(" ,.")
                    for p in re.split(r"\s*,\s*|\s+and\s+", obj_text, flags=re.IGNORECASE)
                    if p.strip(" ,.")
                ]
                if len(obj_parts) > 1:
                    for obj in obj_parts:
                        cleaned.append(f"{stem} {obj}.")
                    continue

        cleaned.append(item)
    return cleaned


def _normalize_for_dedup(statement: str) -> str:
    """Normalize a statement for duplicate detection without altering stored text."""
    return re.sub(r"\s+", " ", statement).strip().rstrip(".!?").lower()


def _content_tokens(statement: str) -> set[str]:
    """Extract meaningful lowercase tokens for near-duplicate detection."""
    return {
        tok
        for tok in re.findall(r"[a-z0-9]+", statement.lower())
        if tok not in _STOP_WORDS and len(tok) > 1
    }


def _is_near_duplicate(candidate: str, seen_token_sets: list[set[str]]) -> bool:
    """Return True if candidate is semantically redundant with an already extracted clause."""
    tokens = _content_tokens(candidate)
    if not tokens:
        return False
    for prev in seen_token_sets:
        if not prev:
            continue
        overlap = len(tokens & prev)
        if overlap / max(len(tokens), len(prev)) >= 0.85:
            return True
    return False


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
    sentence_records = preprocessed.get("sentence_records")
    if not sentence_records:
        sentences = preprocessed.get("sentences") or []
        sentence_records = [
            {
                "original_sentence": s,
                "normalized_sentence": s,
                "language": "en",
                "is_translated": False,
                "is_deferred": False,
                "is_uncertain": False,
                "normalization_note": None,
            }
            for s in sentences
            if isinstance(s, str) and s.strip()
        ]

    requirements: list[dict[str, Any]] = []
    seen_statements: set[str] = set()
    seen_token_sets: list[set[str]] = []

    for rec in sentence_records:
        orig_sentence = str(rec.get("original_sentence") or "").strip()
        norm_sentence = str(rec.get("normalized_sentence") or orig_sentence).strip()
        if not orig_sentence or not norm_sentence:
            continue

        for clause in _split_clauses(norm_sentence):
            dedup_key = _normalize_for_dedup(clause)
            if not dedup_key or dedup_key in seen_statements:
                continue
            if _is_near_duplicate(clause, seen_token_sets):
                continue

            seen_statements.add(dedup_key)
            tokens = _content_tokens(clause)
            if tokens:
                seen_token_sets.append(tokens)
            req_id = f"REQ-{len(requirements) + 1:03d}"
            req_item: dict[str, Any] = {
                "id": req_id,
                "statement": clause,
                "source_sentence": orig_sentence,
            }
            if rec.get("is_translated"):
                req_item["language"] = rec.get("language", "mixed")
                req_item["is_translated"] = True
                req_item["normalization_note"] = rec.get("normalization_note")
            if rec.get("is_deferred"):
                req_item["is_deferred"] = True
            if rec.get("is_uncertain"):
                req_item["is_uncertain"] = True
            requirements.append(req_item)

    return {
        "original_text": original_text,
        "requirements": requirements,
        "total_requirements": len(requirements),
    }
