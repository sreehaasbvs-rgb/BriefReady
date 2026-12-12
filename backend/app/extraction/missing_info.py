import re
from typing import Any

_DOMAIN_PATTERNS: dict[str, re.Pattern[str]] = {
    "ecommerce": re.compile(
        r"\b(?:e-?commerce|online store|web store|shop|marketplace|cart|checkout|sell\s+\w+|catalog|order\s+(?:food\s+)?online|online\s+ordering|place\s+orders?)\b",
        re.IGNORECASE,
    ),
    "portfolio": re.compile(
        r"\b(?:portfolio|personal website|brochure|showcase|resume|cv|landing page|static site|static website)\b",
        re.IGNORECASE,
    ),
    "webapp": re.compile(
        r"\b(?:web\s*app|application|platform|portal|dashboard|saas|booking|system|api|backend|hub|tracker|software|appointments?)\b",
        re.IGNORECASE,
    ),
    "education": re.compile(
        r"\b(?:college|school|university|campus|students?|faculty|attendance|marks|timetable|marksheets?|grades?|courses?)\b",
        re.IGNORECASE,
    ),
}

_ASPECT_RULES: list[dict[str, Any]] = [
    {
        "category": "Dashboard access",
        "item": "Dashboard user roles",
        "field_type": "Single choice",
        "options": [
            "Students only",
            "Both students and faculty",
            "Students, faculty, and admins",
            "Not sure yet",
            "Other",
        ],
        "relevance_domains": set(),
        "relevance_pattern": re.compile(
            r"\b(?:student|students|college|school|university|faculty)\b.*\b(?:dashboard|portal)\b|\b(?:dashboard|portal)\b.*\b(?:student|students|college|school|university|faculty)\b",
            re.IGNORECASE,
        ),
        "specified_pattern": re.compile(r"\b(?:faculty\s+dashboard|teachers?\s+dashboard|only\s+students?)\b", re.IGNORECASE),
        "reason": "Clarifies whether faculty members also need separate dashboards alongside students.",
        "suggested_question": "Should the dashboard be available only to students, or should faculty members also have separate dashboards?",
    },
    {
        "category": "Attendance workflow",
        "item": "Attendance update responsibility",
        "field_type": "Single choice",
        "options": [
            "Faculty members",
            "Administrators",
            "Automated system",
            "Not sure yet",
            "Other",
        ],
        "relevance_domains": set(),
        "relevance_pattern": re.compile(r"\battendance\b", re.IGNORECASE),
        "specified_pattern": re.compile(r"\b(?:faculty\s+(?:mark|update)|automated\s+attendance|biometric)\b", re.IGNORECASE),
        "reason": "Knowing who records and updates attendance determines faculty/admin permissions.",
        "suggested_question": "Who will update attendance: faculty members, administrators, or an automated system?",
    },
    {
        "category": "Marks access",
        "item": "Marks viewing vs marksheet download",
        "field_type": "Single choice",
        "options": [
            "View marks only",
            "View and download marksheets",
            "Not sure yet",
            "Other",
        ],
        "relevance_domains": set(),
        "relevance_pattern": re.compile(r"\b(?:marks|grades|exam\s+results?)\b", re.IGNORECASE),
        "specified_pattern": re.compile(r"\b(?:download\s+marksheet|pdf\s+marksheet|view\s+marks\s+only)\b", re.IGNORECASE),
        "reason": "Clarifies whether PDF marksheet generation/download is required.",
        "suggested_question": "Should students be able to view marks only, or also download their marksheets?",
    },
    {
        "category": "Student management",
        "item": "Admin student record permissions",
        "field_type": "Single choice",
        "options": [
            "Add, edit, and delete",
            "Add and edit only (no delete)",
            "Not sure yet",
            "Other",
        ],
        "relevance_domains": set(),
        "relevance_pattern": re.compile(r"\bmanage\s+student\s+(?:details|records|profiles?)\b", re.IGNORECASE),
        "specified_pattern": re.compile(r"\b(?:add,\s*edit,?\s*and\s*delete|crud|soft\s+delete)\b", re.IGNORECASE),
        "reason": "Clarifies which student record operations administrators should have.",
        "suggested_question": "Should administrators be able to add, edit, and delete student records?",
    },
    {
        "category": "Notification types",
        "item": "Required notification types",
        "field_type": "Multiple choice",
        "options": [
            "Attendance alerts",
            "Marks updates",
            "Timetable changes",
            "Announcements",
            "Other",
        ],
        "relevance_domains": set(),
        "relevance_pattern": re.compile(r"\bnotifications?\b", re.IGNORECASE),
        "specified_pattern": re.compile(r"\b(?:attendance alerts?|marks updates?|timetable changes?|no notifications?)\b", re.IGNORECASE),
        "reason": "Notifications were requested, so specific event triggers need confirmation.",
        "suggested_question": "What types of notifications are required?",
    },
    {
        "category": "Payment requirements",
        "item": "Customer payment methods",
        "field_type": "Multiple choice",
        "options": [
            "UPI",
            "Credit or debit card",
            "Cash on delivery",
            "Net banking",
            "Not sure yet",
            "Other",
        ],
        "relevance_domains": {"ecommerce"},
        "relevance_pattern": re.compile(
            r"\b(?:e-?commerce|store|shop|sell|buy|purchase|checkout|cart|subscription|billing|payment|paid|pay\s+online|prices?|pricing|marketplace)\b",
            re.IGNORECASE,
        ),
        "specified_pattern": re.compile(
            r"\b(?:stripe|paypal|razorpay|square|upi|net banking|cash on delivery|credit card|debit card|payment gateway|apple pay|google pay|currency|currencies|refund policy|no payments?)\b",
            re.IGNORECASE,
        ),
        "reason": "The project involves selling or orders, so we need to know how customers should pay.",
        "suggested_question": "How would you like customers to pay for their orders?",
    },
    {
        "category": "Authentication",
        "item": "Website and account access",
        "field_type": "Single choice",
        "options": [
            "Anyone visiting the website",
            "Registered users only",
            "Both customers and administrators",
            "Not sure yet",
            "Other",
        ],
        "relevance_domains": {"ecommerce", "webapp"},
        "relevance_pattern": re.compile(
            r"\b(?:users?|accounts?|profiles?|customers?|members?|admins?|dashboard|portal|login|sign\s*up|students?|teachers?|learners?|mentors?|clients?|tenants?|managers?|staff|stylists?|authors?|readers?|freelancers?)\b",
            re.IGNORECASE,
        ),
        "specified_pattern": re.compile(
            r"\b(?:oauth|sso|jwt|mfa|2fa|two-factor|passwordless|magic link|email and password|without login|no login|guest checkout|social login|anyone visiting|registered users only)\b",
            re.IGNORECASE,
        ),
        "reason": "We need to know who should be able to sign in or access different parts of the site.",
        "suggested_question": "Who should be able to access the website?",
    },
    {
        "category": "User roles and permissions",
        "item": "Team and admin access levels",
        "field_type": "Single choice",
        "options": [
            "Only one admin account",
            "Multiple staff or admin roles",
            "No admin dashboard needed",
            "Not sure yet",
            "Other",
        ],
        "relevance_domains": {"ecommerce", "webapp"},
        "relevance_pattern": re.compile(
            r"\b(?:users?|admins?|customers?|team|members?|staff|moderators?|dashboard|portal|manage)\b",
            re.IGNORECASE,
        ),
        "specified_pattern": re.compile(
            r"\b(?:rbac|role-based|permissions?|access control|admins?\s+(?:can|must|should)|guests?\s+(?:can|must|should)|only admins?|one admin account)\b",
            re.IGNORECASE,
        ),
        "reason": "Different team members may need different levels of control.",
        "suggested_question": "Do you need different access levels for team members or admins?",
    },
    {
        "category": "Data storage",
        "item": "Saved information and uploads",
        "field_type": "Multiple choice",
        "options": [
            "Customer profiles",
            "Images or media files",
            "Order or booking history",
            "Documents or PDFs",
            "Not sure yet",
            "Other",
        ],
        "relevance_domains": {"ecommerce", "webapp"},
        "relevance_pattern": re.compile(
            r"\b(?:data|records?|profiles?|orders?|products?|history|upload|files?|images?|photos?|videos?|assignments?|submissions?|invoices?|reports?|documents?|attachments?|stock|accounts?|users?|database|store)\b",
            re.IGNORECASE,
        ),
        "specified_pattern": re.compile(
            r"\b(?:sqlite|postgres|postgresql|mysql|mongodb|dynamodb|s3|cloud storage|blob storage|database|retention policy|local storage)\b",
            re.IGNORECASE,
        ),
        "reason": "Knowing what customers or staff need to save helps plan storage and backups.",
        "suggested_question": "What kind of information or files will users need to save or upload?",
    },
    {
        "category": "Notifications",
        "item": "Customer update channels",
        "field_type": "Multiple choice",
        "options": [
            "Email",
            "SMS",
            "WhatsApp",
            "Website notifications",
            "Not sure yet",
            "Other",
        ],
        "relevance_domains": {"ecommerce"},
        "relevance_pattern": re.compile(
            r"\b(?:orders?|book|booking|reserve|time\s*slots?|sessions?|appointments?|schedule|announcements?|events?|alert|notify|notification|reminder|reminders?|confirmation|confirmations?|updates?|messages?|repair|requests?)\b",
            re.IGNORECASE,
        ),
        "specified_pattern": re.compile(
            r"\b(?:email notifications?|sms|whatsapp|push notifications?|in-app notifications?|webhooks?|no notifications?)\b",
            re.IGNORECASE,
        ),
        "reason": "We need to know how customers should be notified about orders or bookings.",
        "suggested_question": "How would you like customers to receive updates about their orders?",
    },
    {
        "category": "Integrations",
        "item": "Connected tools or services",
        "field_type": "Short text",
        "options": None,
        "relevance_domains": set(),
        "relevance_pattern": re.compile(
            r"\b(?:integrat\w+|third-?party|external|api|sync|crm|erp|analytics|shipping|webhook)\b",
            re.IGNORECASE,
        ),
        "specified_pattern": re.compile(
            r"\b(?:stripe|sendgrid|twilio|google analytics|salesforce|hubspot|shopify|google calendar|no integrations?|no third-party)\b",
            re.IGNORECASE,
        ),
        "reason": "Connecting to existing tools affects development scope.",
        "suggested_question": "Are there any existing tools or services you want this connected to?",
    },
    {
        "category": "Security",
        "item": "Sensitive data handling",
        "field_type": "Yes/No",
        "options": None,
        "relevance_domains": {"ecommerce", "webapp"},
        "relevance_pattern": re.compile(
            r"\b(?:password|payment|personal data|user|account|admin|login|auth|api|gdpr|hipaa)\b",
            re.IGNORECASE,
        ),
        "specified_pattern": re.compile(
            r"\b(?:encrypt(?:ed|ion)?|https|ssl|tls|gdpr|hipaa|soc\s*2|rate limit(?:ing)?|csrf|hashing|hashed)\b",
            re.IGNORECASE,
        ),
        "reason": "Handling sensitive personal or financial information requires extra privacy safeguards.",
        "suggested_question": "Will the platform handle sensitive personal, health, or financial information?",
    },
    {
        "category": "Performance",
        "item": "Expected audience size",
        "field_type": "Single choice",
        "options": [
            "Small group (under 100)",
            "Medium audience (100 to 1,000)",
            "Large public launch (1,000+)",
            "Not sure yet",
            "Other",
        ],
        "relevance_domains": {"webapp"},
        "relevance_pattern": re.compile(
            r"\b(?:traffic|concurrent|scale|scalable|real-?time|fast|speed|search|api)\b",
            re.IGNORECASE,
        ),
        "specified_pattern": re.compile(
            r"\b(?:latency|response time|load time|milliseconds?|seconds?|ms|uptime|99(?:\.\d+)?%|concurrent users|throughput)\b",
            re.IGNORECASE,
        ),
        "reason": "Knowing your expected traffic helps size the platform appropriately.",
        "suggested_question": "Roughly how many people do you expect to use the platform at the same time?",
    },
    {
        "category": "Deployment",
        "item": "Domain and hosting readiness",
        "field_type": "Single choice",
        "options": [
            "Yes, already set up",
            "No, I need help setting this up",
            "Not sure yet",
            "Other",
        ],
        "relevance_domains": {"ecommerce", "portfolio", "webapp"},
        "relevance_pattern": re.compile(
            r"\b(?:website|site|app|application|platform|portal|store|api|deploy|host|designs?|showcase|service|studio|shop|salon|screen|tool|software|sheet)\b",
            re.IGNORECASE,
        ),
        "specified_pattern": re.compile(
            r"\b(?:aws|gcp|azure|vercel|netlify|heroku|docker|kubernetes|on-?premise|hosting|ci/cd|github pages)\b",
            re.IGNORECASE,
        ),
        "reason": "Knowing whether a domain or hosting account exists helps plan launch steps.",
        "suggested_question": "Do you already have a website domain or hosting account?",
    },
    {
        "category": "Maintenance",
        "item": "Post-launch content updates",
        "field_type": "Single choice",
        "options": [
            "I will update it myself via an admin dashboard",
            "My team will manage it",
            "I would like ongoing developer support",
            "Not sure yet",
            "Other",
        ],
        "relevance_domains": {"ecommerce", "portfolio", "webapp"},
        "relevance_pattern": re.compile(
            r"\b(?:website|site|app|application|platform|portal|store|content|blog|portfolio|designs?|photos?|showcase|menu|catalog)\b",
            re.IGNORECASE,
        ),
        "specified_pattern": re.compile(
            r"\b(?:maintenance|sla|monitoring|logging|cms|content management|admin dashboard|self-hosted updates|no ongoing maintenance)\b",
            re.IGNORECASE,
        ),
        "reason": "Knowing how you want to manage updates after launch helps decide whether an admin editing interface is needed.",
        "suggested_question": "Would you like to update content, items, or prices yourself through an admin dashboard?",
    },
    {
        "category": "Order fulfillment",
        "item": "Order delivery and pickup options",
        "field_type": "Multiple choice",
        "options": [
            "Pickup or takeaway",
            "Local delivery",
            "Standard shipping",
            "Digital delivery",
            "Not sure yet",
            "Other",
        ],
        "relevance_domains": set(),
        "relevance_pattern": re.compile(
            r"\b(?:order\s+(?:food\s+)?online|online\s+ordering|place\s+orders?|food\s+orders?|checkout)\b",
            re.IGNORECASE,
        ),
        "specified_pattern": re.compile(
            r"\b(?:pickup|takeaway|dine-?in|local delivery|home delivery|shipping|courier|digital delivery)\b",
            re.IGNORECASE,
        ),
        "reason": "Online ordering workflows depend on whether customers pick up orders, receive local delivery, or use shipping.",
        "suggested_question": "How should customers receive their orders (for example, pickup, local delivery, or shipping)?",
    },
    {
        "category": "Timeline and scope",
        "item": "Target launch timeframe and MVP priority",
        "field_type": "Single choice",
        "options": [
            "Launch core features first within 2-4 weeks",
            "Full-featured launch within 1-2 months",
            "Flexible timeline based on scope",
            "Not sure yet",
            "Other",
        ],
        "relevance_domains": set(),
        "relevance_pattern": re.compile(
            r"\b(?:no\s+fixed\s+budget|don't\s+have\s+a\s+fixed\s+budget|as\s+soon\s+as\s+possible|asap|timeline|budget)\b",
            re.IGNORECASE,
        ),
        "specified_pattern": re.compile(
            r"\b(?:within\s+\d+\s+(?:weeks?|months?)|by\s+(?:january|february|march|april|may|june|july|august|september|october|november|december)|\$\d+|usd\s*\d+|eur\s*\d+)\b",
            re.IGNORECASE,
        ),
        "reason": "Clarifying launch timing and whether to start with a core first version helps prioritize the roadmap.",
        "suggested_question": "What is your target launch timeframe, and would you prefer to launch core features first?",
    },
]


def _detect_domains(text: str) -> set[str]:
    """Identify high-level project domains present in the description."""
    return {
        domain for domain, pattern in _DOMAIN_PATTERNS.items() if pattern.search(text)
    }


def detect_missing_information(
    original_description: str | None,
    extracted: dict[str, Any] | None = None,
    classified: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Identify relevant missing project details without inventing requirements.

    Uses the original description plus any extracted/classified requirements to
    determine which project aspects are relevant yet unspecified.
    """
    safe_description = original_description or ""
    if not safe_description.strip():
        return {
            "original_text": safe_description,
            "missing_information": [],
            "total_missing": 0,
        }

    combined_parts = [safe_description]
    if extracted:
        for req in extracted.get("requirements") or []:
            if isinstance(req, dict) and req.get("statement"):
                combined_parts.append(str(req["statement"]))
    if classified:
        for req in classified.get("classified_requirements") or []:
            if isinstance(req, dict) and req.get("statement"):
                combined_parts.append(str(req["statement"]))

    combined_text = "\n".join(combined_parts)
    domains = _detect_domains(combined_text)

    missing_items: list[dict[str, str]] = []
    seen_categories: set[str] = set()

    for rule in _ASPECT_RULES:
        category = rule["category"]
        if category in seen_categories:
            continue

        exclude_domains = rule.get("exclude_domains") or set()
        if domains & exclude_domains:
            continue

        is_relevant = bool(domains & rule["relevance_domains"]) or bool(
            rule["relevance_pattern"].search(combined_text)
        )
        if not is_relevant:
            continue

        if rule["specified_pattern"].search(combined_text):
            continue

        # Education-specific Security / privacy tailoring & generic-overlap avoidance
        item_name = rule["item"]
        reason_text = rule["reason"]
        suggested_q = rule["suggested_question"]
        field_type = rule.get("field_type", "Short text")
        options = rule.get("options")

        if category == "Security" and "education" in domains:
            item_name = "Student information visibility and role permissions"
            reason_text = "Clarifies which student academic and personal details faculty and admins can access."
            suggested_q = "What student information should be visible to faculty members and administrators?"
            field_type = "Single choice"
            options = [
                "Only academic information",
                "Academic and personal information",
                "Different access permissions for different roles",
                "Not sure yet",
                "Other",
            ]

        decision_type = (
            "technical_planning"
            if category in {"Deployment", "Performance", "Integrations"}
            else "missing_requirement"
        )

        seen_categories.add(category)
        missing_items.append(
            {
                "item": item_name,
                "category": category,
                "decision_type": decision_type,
                "reason": reason_text,
                "suggested_question": suggested_q,
                "field_type": field_type,
                "options": options,
                "supporting_context": safe_description,
            }
        )

    return {
        "original_text": safe_description,
        "missing_information": missing_items,
        "total_missing": len(missing_items),
    }
