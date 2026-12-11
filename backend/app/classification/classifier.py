import re
from typing import Any

_NON_FUNCTIONAL_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("performance/latency", re.compile(r"\b(?:fast|speed|latency|response time|load time|throughput|milliseconds?|seconds?|ms|scalable|scalability|concurrent|performance)\b", re.IGNORECASE)),
    ("security/privacy", re.compile(r"\b(?:encrypt(?:ed|ion)?|ssl|tls|https|gdpr|hipaa|soc\s*2|compliance|compliant|secure|security|vulnerability|plain-?text)\b", re.IGNORECASE)),
    ("availability/reliability", re.compile(r"\b(?:uptime|availability|available|downtime|fault-?tolerant|backup|recovery|reliable|reliability)\b|\b99(?:\.\d+)?%", re.IGNORECASE)),
    ("usability/accessibility", re.compile(r"\b(?:accessible|accessibility|wcag|responsive|mobile-?friendly|user-?friendly)\b", re.IGNORECASE)),
    ("compatibility/maintainability", re.compile(r"\b(?:cross-?browser|cross-?platform|maintainable|modular|auditability)\b", re.IGNORECASE)),
]

_FUNCTIONAL_PATTERN = re.compile(
    r"\b(?:register|sign\s*up|log\s*in|login|log\s*out|logout|authenticate|create|edit|update|delete|remove|view|display|show|export|import|upload|download|search|filter|sort|send|receive|notify|notification|approve|reject|manage|assign|book|schedule|reschedule|reserve|pay|purchase|buy|sell|order|browse|checkout|calculate|generate|track|submit|reset|share|watch|grade|post|pick|choose|block|check|type)\b",
    re.IGNORECASE,
)


def _classify_statement(statement: str) -> tuple[str, str]:
    """Classify a single requirement statement into Functional, Non-functional, or Unclear."""
    nfr_matches = [
        label for label, pattern in _NON_FUNCTIONAL_PATTERNS if pattern.search(statement)
    ]
    fr_matches = _FUNCTIONAL_PATTERN.findall(statement)

    if nfr_matches and not fr_matches:
        matched = ", ".join(nfr_matches)
        return (
            "Non-functional",
            f"Matches non-functional quality attribute(s): {matched}.",
        )

    if fr_matches and not nfr_matches:
        unique_actions = ", ".join(dict.fromkeys(action.lower() for action in fr_matches))
        return (
            "Functional",
            f"Describes specific system or user behavior: {unique_actions}.",
        )

    if fr_matches and nfr_matches:
        return (
            "Unclear",
            "Contains both functional behavior and non-functional quality indicators; needs clarification or splitting.",
        )

    return (
        "Unclear",
        "Statement lacks clear functional behavior or measurable non-functional quality attributes.",
    )


def classify_requirements(extracted: dict[str, Any] | None) -> dict[str, Any]:
    """Classify extracted requirements into Functional, Non-functional, or Unclear.

    Preserves requirement IDs, original statements, and supporting source_sentence
    evidence without modifying the original meaning.
    """
    if not extracted:
        return {
            "original_text": "",
            "classified_requirements": [],
            "total_requirements": 0,
        }

    original_text = extracted.get("original_text", "")
    requirements = extracted.get("requirements") or []

    classified: list[dict[str, str]] = []
    for req in requirements:
        if not isinstance(req, dict):
            continue

        req_id = req.get("id", "")
        statement = req.get("statement", "")
        source_sentence = req.get("source_sentence", "")

        if not isinstance(statement, str) or not statement.strip():
            continue

        category, reason = _classify_statement(statement)
        classified.append(
            {
                "id": req_id,
                "statement": statement,
                "category": category,
                "reason": reason,
                "source_sentence": source_sentence,
            }
        )

    return {
        "original_text": original_text,
        "classified_requirements": classified,
        "total_requirements": len(classified),
    }
