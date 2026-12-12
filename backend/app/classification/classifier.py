import re
from typing import Any

_INFRASTRUCTURE_PATTERN = re.compile(
    r"\b(?:domain(?:\s+name)?|hosting(?:\s+account)?|web\s+host|server|cloud|aws|gcp|azure|vercel|netlify|heroku|docker|kubernetes|ci/cd|deploy(?:ment)?|dns|ssl\s+certificate|staging|production\s+environment)\b",
    re.IGNORECASE,
)

_TECHNICAL_PATTERN = re.compile(
    r"\b(?:api|rest|graphql|webhook|database|sql|sqlite|postgres(?:ql)?|mysql|mongodb|redis|stripe|paypal|razorpay|oauth|sso|jwt|third-?party|integrat\w+|sdk|backend|frontend|architecture)\b",
    re.IGNORECASE,
)

_UI_UX_CONCRETE_PATTERN = re.compile(
    r"(?:#[0-9a-f]{3,8}\b|"
    r"\b(?:dark[\s-]+mode|light[\s-]+mode|high[\s-]+contrast|minimalist|"
    r"color\s*(?:palette|scheme)|colours?|warm\s+colou?rs?|brand(?:ing)?|logo|"
    r"typography|fonts?|layout|wireframe|theme|visual\s+style|ui\s+wise|"
    r"navigation\s+(?:bar|menu)|hero\s+section|"
    r"(?:red|amber|orange|green|blue|teal|coral)\s*(?:/\s*(?:red|amber|orange|green|blue)\s+)?(?:badges?|theme|accent|highlights?))\b)",
    re.IGNORECASE,
)
_UI_DIRECTIVE_CUE_PATTERN = re.compile(
    r"\b(?:ui\s+wise|visual\s+style|theme|dark[\s-]+mode|light[\s-]+mode|high[\s-]+contrast|"
    r"color\s*(?:palette|scheme)|layout|wireframe|badges?)\b",
    re.IGNORECASE,
)

_CONSTRAINT_PATTERN = re.compile(
    r"\b(?:budget|fixed\s+budget|cost\s+limit|deadline|timeline|launch\s+(?:date|asap|as\s+soon\s+as\s+possible)|as\s+soon\s+as\s+possible|within\s+\d+\s+(?:days?|weeks?|months?)|gdpr|hipaa|soc\s*2|compliance|compliant|out\s+of\s+scope|not\s+required|must\s+not\s+(?:include|be\s+mandatory))\b",
    re.IGNORECASE,
)

_BUSINESS_PATTERN = re.compile(
    r"\b(?:own\s+a\s+(?:small\s+)?(?:business|cafe|restaurant|shop|store|salon|studio|clinic|agency)|"
    r"(?:need|want|looking\s+for|build|create)\s+a\s+(?:website|web\s*app|app|platform|portal|system)\s+for\s+(?:my|our|a|the)\s+"
    r"(?:college|school|university|institute|academy|clinic|hospital|business|company|organization|organisation|agency|restaurant|cafe|store|shop|salon|studio)|"
    r"(?:need|want|looking\s+for|build|create)\s+a\s+(?:college|school|university|clinic|hospital|ecommerce|e-?commerce|business|booking|portfolio)\s+(?:website|web\s*app|app|platform|portal|system)|"
    r"business\s+(?:website|model|goal|objective)|target\s+(?:audience|market|customers?)|revenue|monetization|pricing\s+model)\b",
    re.IGNORECASE,
)

_NON_FUNCTIONAL_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("performance/latency", re.compile(r"\b(?:fast|speed|latency|response time|load time|throughput|milliseconds?|seconds?|ms|scalable|scalability|concurrent|performance)\b", re.IGNORECASE)),
    ("security/privacy", re.compile(r"\b(?:encrypt(?:ed|ion)?|ssl|tls|https|gdpr|hipaa|soc\s*2|compliance|compliant|secure|security|vulnerability|plain-?text)\b", re.IGNORECASE)),
    ("availability/reliability", re.compile(r"\b(?:uptime|availability|available|downtime|fault-?tolerant|backup|recovery|reliable|reliability)\b|\b99(?:\.\d+)?%", re.IGNORECASE)),
    ("usability/accessibility", re.compile(r"\b(?:accessible|accessibility|wcag|responsive|mobile-?friendly|mobile\s+phones?|smartphones?|tablets?|work\s+properly\s+on\s+mobile|easy\s+to\s+use\s+on\s+a\s+phone|user-?friendly)\b", re.IGNORECASE)),
    ("compatibility/maintainability", re.compile(r"\b(?:cross-?browser|cross-?platform|maintainable|modular|auditability)\b", re.IGNORECASE)),
]

_VAGUE_UI_PATTERN = re.compile(
    r"\b(?:modern|nice|good|better|attractive|clean|cool|sleek|awesome)\b",
    re.IGNORECASE,
)

_FUNCTIONAL_PATTERN = re.compile(
    r"\b(?:register|sign\s*up|log\s*in|login|log\s*out|logout|authenticate|create|edit|update|delete|remove|view|display|show|see|know|export|import|upload|download\w*|search|filter|sort|send|receive|notify|notification|approve|reject|manage|assign|book|schedule|reschedule|reserve|pay|purchase|buy|sell|order|browse|checkout|calculate|generate|track|submit|reset|share|watch|grade|post|pick|choose|block|check|type|enforce|trigger|alert|monitor|log|scan|sync|verify|validate|dispatch|billing|invoic\w*)\b",
    re.IGNORECASE,
)


def _classify_statement(statement: str, context: str = "") -> tuple[str, str]:
    """Classify a single requirement statement using full context rather than isolated keywords."""
    full_text = f"{statement} {context}".strip()

    # 1. Explicit infrastructure / deployment context (checked before generic keywords like 'account')
    if _INFRASTRUCTURE_PATTERN.search(statement) or (
        context and _INFRASTRUCTURE_PATTERN.search(context) and not _FUNCTIONAL_PATTERN.search(statement)
    ):
        return (
            "Infrastructure",
            "Relates to domain, hosting, server, or deployment infrastructure.",
        )

    # 2. Explicit constraints (budget, timeline, launch deadlines, compliance, exclusions)
    if _CONSTRAINT_PATTERN.search(statement):
        return (
            "Constraint",
            "Defines a project constraint such as budget, timeline, compliance, or scope boundary.",
        )

    nfr_matches = [
        label for label, pattern in _NON_FUNCTIONAL_PATTERNS if pattern.search(statement)
    ]
    fr_matches = _FUNCTIONAL_PATTERN.findall(statement)

    # 3. Concrete UI/UX specifications (colors, theme, layout, branding)
    if _UI_UX_CONCRETE_PATTERN.search(statement) and (
        not fr_matches
        or (
            _UI_DIRECTIVE_CUE_PATTERN.search(statement)
            and not re.search(
                r"\b(?:users?|customers?|patients?|students?|drivers?|admins?)\s+(?:can|must|should|will)\s+",
                statement,
                re.IGNORECASE,
            )
        )
    ):
        return (
            "UI/UX",
            "Specifies concrete visual design, layout, branding, or user interface styling.",
        )

    # 4. Technical architecture / API / database / integration specifications
    if _TECHNICAL_PATTERN.search(statement) and not fr_matches:
        return (
            "Technical",
            "Specifies technical architecture, database, API, or third-party integration details.",
        )

    # 5. Non-functional quality attributes (responsive, security, uptime, performance)
    if nfr_matches and not fr_matches:
        matched = ", ".join(nfr_matches)
        return (
            "Non-functional",
            f"Matches non-functional quality attribute(s): {matched}.",
        )

    # 6. Functional behaviors
    if fr_matches and not nfr_matches:
        unique_actions = ", ".join(dict.fromkeys(action.lower() for action in fr_matches))
        return (
            "Functional",
            f"Describes specific system or user behavior: {unique_actions}.",
        )

    if not nfr_matches and re.search(
        r"\b(?:must\s+(?:support|include|provide|allow|enable|have)|should\s+have|login\s+facility|separate\s+dashboard|notifications?\s+(?:feature|are\s+required|is\s+required)|user\s+profile|user\s+accounts?)\b",
        statement,
        re.IGNORECASE,
    ):
        return (
            "Functional",
            "Describes a required system capability or user-facing feature.",
        )

    # 7. Mixed functional + non-functional indicators
    if fr_matches and nfr_matches:
        # If it is a vague speed/quality word like "fast", keep Unclear for clarification
        if "performance/latency" in nfr_matches and re.search(r"\bfast\b", statement, re.IGNORECASE):
            return (
                "Unclear",
                "Contains both functional behavior and non-functional quality indicators; needs clarification or splitting.",
            )
        # If it combines UI/UX responsiveness with a vague adjective (e.g. "look attractive and work properly on mobile phones")
        if _VAGUE_UI_PATTERN.search(statement):
            return (
                "Unclear",
                "Contains both vague visual expectations and concrete quality attributes; needs clarification.",
            )
        return (
            "Unclear",
            "Contains both functional behavior and non-functional quality indicators; needs clarification or splitting.",
        )

    # 8. Business context / goals (only when not a vague quality phrase)
    if (
        (_BUSINESS_PATTERN.search(statement) or re.search(r"\b(?:web\s+dashboard|companion\s+pwa|billing\s+portal|dispatch\s+portal)\b", statement, re.IGNORECASE))
        and not _VAGUE_UI_PATTERN.search(statement)
    ):
        return (
            "Business",
            "Describes business context, domain background, or commercial objectives.",
        )

    return (
        "Unclear",
        "Statement lacks clear functional behavior or measurable non-functional quality attributes.",
    )


def classify_requirements(extracted: dict[str, Any] | None) -> dict[str, Any]:
    """Classify extracted requirements using full context.

    Supports Functional, Non-functional, UI/UX, Business, Technical,
    Infrastructure, Constraint, and Unclear categories while preserving
    requirement IDs, original statements, and supporting source_sentence evidence.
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
        context = req.get("context", "")

        if not isinstance(statement, str) or not statement.strip():
            continue

        if req.get("is_deferred") and req.get("is_uncertain"):
            category, reason = (
                "Constraint",
                "Specific details are undecided and pending client clarification.",
            )
        elif req.get("is_deferred"):
            category, reason = (
                "Constraint",
                "Deferred scope item; not confirmed for initial release.",
            )
        elif req.get("is_uncertain"):
            category, reason = (
                "Unclear",
                "Uncertain regional or informal phrasing; requires clarification.",
            )
        else:
            category, reason = _classify_statement(statement, context=str(context or ""))

        classified_item: dict[str, Any] = {
            "id": req_id,
            "statement": statement,
            "category": category,
            "reason": reason,
            "source_sentence": source_sentence,
        }
        for meta_key in ("language", "is_translated", "is_deferred", "is_uncertain", "normalization_note"):
            if meta_key in req:
                classified_item[meta_key] = req[meta_key]
        classified.append(classified_item)

    return {
        "original_text": original_text,
        "classified_requirements": classified,
        "total_requirements": len(classified),
    }
