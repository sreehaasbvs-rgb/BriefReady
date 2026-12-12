import re
from typing import Any

from app.extraction.conflicts import (
    detect_conditional_dependencies,
    detect_contradictions,
    detect_named_roles,
)
from app.nlp.preprocessing import preprocess_description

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
        r"\b(?:college|school|university|campus|students?|faculty|teachers?|professors?|classroom|courses?|semester|syllabus|marks|timetable|marksheets?|grades?)\b",
        re.IGNORECASE,
    ),
}

_CUSTOMER_AUTH_SPECIFIED_PATTERN = re.compile(
    r"\b(?:otp|customer\s+log\s*in|phone\s+log\s*in|mobile\s+log\s*in|user\s+log\s*in|"
    r"customers?\s+(?:can|must|should)\s+(?:log\s*in|sign\s*in|register))\b",
    re.IGNORECASE,
)
_ADMIN_ROLE_SPECIFIED_PATTERN = re.compile(
    r"\b(?:admin(?:s|istrators?)?|admin\s+dashboard|admin\s+panel|dashboard)\b",
    re.IGNORECASE,
)
_MOBILE_APP_PATTERN = re.compile(
    r"\b(?:android|ios|mobile\s+apps?|native\s+apps?|play\s+store|app\s+store)\b",
    re.IGNORECASE,
)
_WEB_PRESENCE_PATTERN = re.compile(
    r"\b(?:website|web\s*site|web\s+app(?:lication)?|web\s+portal|web\s+store|web\s+dashboard|landing\s+page)\b",
    re.IGNORECASE,
)
_RETAIL_STOREFRONT_PATTERN = re.compile(
    r"\b(?:cart|shopping\s+cart|checkout|storefront|online\s+store|e-?commerce|"
    r"shop|menu|catalog|catalogue|food\s+orders?|place\s+orders?|online\s+ordering|"
    r"jewelry|merchandise|retail|buy|sell)\b",
    re.IGNORECASE,
)
_B2B_BILLING_PATTERN = re.compile(
    r"\b(?:billing|invoicing|invoices?|statements?|b2b|customer\s+billing\s+portal)\b",
    re.IGNORECASE,
)
_CONTENT_PUBLISHING_PATTERN = re.compile(
    r"\b(?:catalog|catalogue|products?|menu|pricing|prices?|blog|cms|storefront|listings?|"
    r"e-?commerce|online\s+store|shop|portfolio|personal\s+website|showcase|photography|past\s+home\s+designs)\b",
    re.IGNORECASE,
)
_ORDER_BOOKING_CONTEXT_PATTERN = re.compile(
    r"\b(?:orders?|book|booking|reserve|time\s*slots?|sessions?|appointments?|repair|"
    r"announcements?|events?|reminders?|confirmations?|e-?commerce|store|shop)\b",
    re.IGNORECASE,
)
_DESIGN_SPECIFIED_PATTERN = re.compile(
    r"(?:#[0-9a-f]{3,8}\b|"
    r"\b(?:dark[\s-]+mode|light[\s-]+mode|high[\s-]+contrast|minimalist|brand\s+colors?|"
    r"color\s*(?:palette|scheme)|monochrome|wireframe|typography|brand\s+guidelines)\b|"
    r"\b(?:red|amber|orange|green|blue|teal|coral|gold|navy)\s*"
    r"(?:/\s*(?:red|amber|orange|green|blue|coral)\s+)?(?:badges?|buttons?|theme|accent|indicators?|highlights?)\b)",
    re.IGNORECASE,
)


def _is_aspect_suppressed(category: str, combined_text: str) -> bool:
    """Apply cross-aspect and platform-aware suppression checks on normalized text."""
    if category == "Authentication":
        if _CUSTOMER_AUTH_SPECIFIED_PATTERN.search(combined_text) and _ADMIN_ROLE_SPECIFIED_PATTERN.search(combined_text):
            return True
    if category == "Deployment":
        if _MOBILE_APP_PATTERN.search(combined_text) and not _WEB_PRESENCE_PATTERN.search(combined_text):
            return True
    if category == "Payment requirements":
        # Gate consumer checkout/UPI/COD behind retail/storefront signals; do not fire on B2B billing portals alone
        if not _RETAIL_STOREFRONT_PATTERN.search(combined_text) and _B2B_BILLING_PATTERN.search(combined_text):
            return True
    if category == "Billing workflow":
        if _RETAIL_STOREFRONT_PATTERN.search(combined_text):
            return True
    if category in {"Dashboard access", "Marks access", "Student management"}:
        if not _DOMAIN_PATTERNS["education"].search(combined_text):
            return True
    if category == "Maintenance":
        # Gate "update content, items, or prices yourself" strictly behind storefront/CMS/catalog/portfolio signals
        if (
            not _RETAIL_STOREFRONT_PATTERN.search(combined_text)
            and not _CONTENT_PUBLISHING_PATTERN.search(combined_text)
            and not _DOMAIN_PATTERNS["portfolio"].search(combined_text)
        ):
            return True
    if category == "Notifications":
        # Avoid consumer "updates about their orders" on operational B2B telemetry/alert briefs
        if not _ORDER_BOOKING_CONTEXT_PATTERN.search(combined_text) and not _DOMAIN_PATTERNS["ecommerce"].search(combined_text):
            return True
    return False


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
            r"\b(?:stripe|paypal|razorpay|square|upi|net\s*banking|cash\s*on\s*delivery|cod|"
            r"credit\s*(?:or\s+debit\s*)?card|debit\s*card|payment\s*gateway|apple\s*pay|"
            r"google\s*pay|currency|currencies|refund\s*policy|no\s+payments?)\b",
            re.IGNORECASE,
        ),
        "reason": "The project involves selling or orders, so we need to know how customers should pay.",
        "suggested_question": "How would you like customers to pay for their orders?",
    },
    {
        "category": "Billing workflow",
        "item": "B2B billing and invoicing workflow",
        "field_type": "Single choice",
        "options": [
            "Automated invoice generation (PDF/email + net terms)",
            "Online B2B payments (card/ACH/wire transfer)",
            "Both automated invoicing and online payment collection",
            "Not sure yet",
            "Other",
        ],
        "relevance_domains": set(),
        "relevance_pattern": re.compile(
            r"\b(?:billing|invoicing|invoices?|statements?|b2b|customer\s+billing\s+portal)\b",
            re.IGNORECASE,
        ),
        "specified_pattern": re.compile(
            r"\b(?:stripe|ach|wire\s+transfer|net-?\d+|invoice\s+template|pdf\s+invoice|gst|tax\s+rate|quickbooks|xero)\b",
            re.IGNORECASE,
        ),
        "reason": "B2B customer billing portals require confirming whether to generate settlement invoices or collect online payments.",
        "suggested_question": "For the customer billing portal, should the system generate automated invoices for net-terms settlement or process online B2B payments directly?",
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
    {
        "category": "Delivery SLA",
        "item": "Fast delivery SLA and coverage area",
        "field_type": "Short text",
        "options": None,
        "relevance_domains": set(),
        "relevance_pattern": re.compile(
            r"\b(?:fast\s+delivery|express\s+delivery)\b",
            re.IGNORECASE,
        ),
        "specified_pattern": re.compile(
            r"\b(?:minutes?|mins?|hours?|hrs?|same-?day|next-?day|radius|zones?|"
            r"coverage\s+area|service\s+area|delivery\s+area|"
            r"\d+\s*(?:km|kms|kilometers?|kilometres?|miles?)|pin\s*codes?|zip\s*codes?)\b",
            re.IGNORECASE,
        ),
        "reason": "Fast or express delivery requires a clear target delivery time window (SLA) and coverage radius or zones.",
        "suggested_question": "What target delivery time window (for example, 30 minutes or same-day) and delivery radius or service zones should apply for fast delivery?",
    },
    {
        "category": "Promotions and discounts",
        "item": "Coupon and discount rules",
        "field_type": "Short text",
        "options": None,
        "relevance_domains": set(),
        "relevance_pattern": re.compile(
            r"\b(?:coupons?|discounts?|promo\s+codes?|vouchers?)\b",
            re.IGNORECASE,
        ),
        "specified_pattern": re.compile(
            r"(?:\bflat\b|\bpercentage\b|\bpercent\b|\b\d+\s*%|\bminimum\s+order\b|\bmin\s+order\b|"
            r"\bexpir(?:y|ation|es?)\b|\bvalid\s+(?:till|until|for)\b)",
            re.IGNORECASE,
        ),
        "reason": "Coupons and discounts require clear rules for discount type, minimum order amount, and expiry.",
        "suggested_question": "What discount rules should apply for coupons (for example, flat amount or percentage off, minimum order value, and expiry rules)?",
    },
    {
        "category": "Data migration",
        "item": "Legacy data import format",
        "field_type": "Single choice",
        "options": [
            "Excel or CSV spreadsheet",
            "Tally",
            "Existing POS system",
            "Not sure yet",
            "Other",
        ],
        "relevance_domains": set(),
        "relevance_pattern": re.compile(
            r"\b(?:import\s+(?:old\s+)?(?:stock|data|records?|products?|items?|inventory)|"
            r"migrate\s+(?:old\s+)?(?:data|stock|records?|inventory)|"
            r"existing\s+inventory|legacy\s+(?:data|inventory|stock)|data\s+migration)\b",
            re.IGNORECASE,
        ),
        "specified_pattern": re.compile(
            r"\b(?:csv|excel|xlsx?|spreadsheet|tally|pos|point\s+of\s+sale|database|sql|json|xml)\b",
            re.IGNORECASE,
        ),
        "reason": "Importing existing inventory or legacy data requires knowing the source file format or system.",
        "suggested_question": "What format or system is your existing inventory or legacy data currently stored in (for example, CSV, Excel, Tally, or POS software)?",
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

    preprocessed = preprocess_description(safe_description)
    retracted_features: list[str] = []
    if isinstance(extracted, dict):
        retracted_features = list(extracted.get("retracted_features") or [])

    combined_parts: list[str] = []
    if retracted_features:
        # When mid-thread reversals occurred, prefer active non-retracted statements over raw brief lines
        for req in (extracted.get("requirements") or []) if isinstance(extracted, dict) else []:
            if isinstance(req, dict) and req.get("statement"):
                combined_parts.append(str(req["statement"]))
    else:
        combined_parts.append(preprocessed.get("cleaned_text") or safe_description)
        for rec in preprocessed.get("sentence_records") or []:
            if isinstance(rec, dict) and rec.get("normalized_sentence"):
                combined_parts.append(str(rec["normalized_sentence"]))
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

    # Priority 1: Detect unresolved contradictions and conditional/pending dependencies first
    contradictions = (
        list(extracted.get("contradictions") or [])
        if isinstance(extracted, dict) and extracted.get("contradictions") is not None
        else []
    )
    conditional_dependencies = (
        list(extracted.get("conditional_dependencies") or [])
        if isinstance(extracted, dict) and extracted.get("conditional_dependencies") is not None
        else []
    )

    if not contradictions:
        clause_source: list[Any] = [
            {
                "text": str(rec.get("normalized_sentence") or rec.get("original_sentence") or ""),
                "source_sentence": str(rec.get("original_sentence") or rec.get("normalized_sentence") or ""),
            }
            for rec in (preprocessed.get("sentence_records") or [])
            if isinstance(rec, dict)
            and str(rec.get("normalized_sentence") or rec.get("original_sentence") or "").strip()
        ]
        if not clause_source and isinstance(extracted, dict) and extracted.get("requirements"):
            clause_source = list(extracted.get("requirements") or [])
        contradictions = detect_contradictions(clause_source, retracted_features)

    if not conditional_dependencies:
        norm_sentences = [
            str(rec.get("normalized_sentence") or rec.get("original_sentence") or "").strip()
            for rec in (preprocessed.get("sentence_records") or [])
            if isinstance(rec, dict)
            and str(rec.get("normalized_sentence") or rec.get("original_sentence") or "").strip()
        ]
        conditional_dependencies = detect_conditional_dependencies(
            norm_sentences, retracted_features
        )

    named_roles = (
        list(extracted.get("named_roles") or [])
        if isinstance(extracted, dict) and extracted.get("named_roles")
        else detect_named_roles(combined_text)
    )

    missing_items: list[dict[str, Any]] = []
    seen_categories: set[str] = set()

    for conflict in contradictions:
        topic = conflict.get("topic") or "conflicting requirement"
        missing_items.append(
            {
                "item": f"Resolve conflicting rules: {topic}",
                "category": "Conflicting requirements",
                "decision_type": "conflict_resolution",
                "priority": "High",
                "reason": conflict.get("reason") or "Brief contains conflicting statements.",
                "suggested_question": conflict.get("question") or "",
                "field_type": conflict.get("field_type") or "Single choice",
                "options": conflict.get("options"),
                "supporting_context": safe_description,
            }
        )

    for dep in conditional_dependencies:
        topic = dep.get("topic") or "external dependency"
        missing_items.append(
            {
                "item": f"Lock conditional baseline: {topic}",
                "category": "Conditional dependency",
                "decision_type": "conditional_baseline",
                "priority": "High",
                "reason": dep.get("reason") or "Feature depends on external approval or fallback choice.",
                "suggested_question": dep.get("question") or "",
                "field_type": dep.get("field_type") or "Single choice",
                "options": dep.get("options"),
                "supporting_context": safe_description,
            }
        )

    has_conditional_integration = any(
        re.search(r"\b(?:integrat|sensor|api|vendor)\b", str(d.get("topic") or ""), re.IGNORECASE)
        for d in conditional_dependencies
    )

    for rule in _ASPECT_RULES:
        category = rule["category"]
        if category in seen_categories:
            continue

        exclude_domains = rule.get("exclude_domains") or set()
        if domains & exclude_domains:
            continue

        if _is_aspect_suppressed(category, combined_text):
            continue

        if category == "Integrations" and has_conditional_integration:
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

        if category == "User roles and permissions" and len(named_roles) >= 2:
            roles_str = ", ".join(named_roles[:5])
            item_name = f"Role permissions and access control ({roles_str})"
            reason_text = (
                f"Multiple operational roles were identified ({roles_str}); "
                "each role's access boundaries and login approach need confirmation."
            )
            suggested_q = (
                f"For the roles in your brief ({roles_str}), should each role have "
                "separate sign-in accounts and permission levels?"
            )
            field_type = "Single choice"
            options = [
                "Yes, separate accounts and permissions per role",
                "Separate role dashboards with shared operator access",
                "Admin and standard user access levels only",
                "Not sure yet",
                "Other",
            ]

        # Attendance workflow: scope academic "faculty members" strictly to education briefs
        has_attendance_conflict = any(
            re.search(r"\b(?:attendance|check[\s-]?in|rfid|face)\b", str(c.get("topic") or ""), re.IGNORECASE)
            for c in contradictions
        )
        if category == "Attendance workflow" and "education" not in domains:
            if has_attendance_conflict:
                continue
            item_name = "Workforce attendance approval"
            reason_text = "Clarifies who reviews and approves daily worker attendance and shift check-in logs."
            suggested_q = "Who should review and approve worker attendance and shift check-in logs?"
            field_type = "Single choice"
            options = [
                "Site supervisors or managers",
                "HR or administrators",
                "Automated check-in rules",
                "Not sure yet",
                "Other",
            ]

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

    result: dict[str, Any] = {
        "original_text": safe_description,
        "missing_information": missing_items,
        "total_missing": len(missing_items),
    }
    if contradictions:
        result["contradictions"] = contradictions
    if conditional_dependencies:
        result["conditional_dependencies"] = conditional_dependencies
    if named_roles:
        result["named_roles"] = named_roles
    if retracted_features:
        result["retracted_features"] = retracted_features
    return result
