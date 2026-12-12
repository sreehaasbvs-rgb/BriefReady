import re
from typing import Any

_NO_OFFLINE_CONFLICT_RE = re.compile(
    r"\b(?:skip|disable|no|without|avoid|drop|omit)\s+"
    r"(?:offline(?:\s+(?:storage|mode|support|caching|sync|queuing|queue))?|local\s+caching)\b"
    r"|\breal-?time\s+sync\s+(?:is\s+fine|only)\b",
    re.IGNORECASE,
)
_REQ_OFFLINE_CONFLICT_RE = re.compile(
    r"\b(?:zero\s+(?:cellular\s+)?signal|no\s+internet(?:\s+connection)?|"
    r"offline\s+(?:support|mode|queuing|queue|storage|sync|capable)|"
    r"work\s+offline|without\s+(?:internet|cellular|network|connectivity)|"
    r"no\s+(?:wifi|network|cellular|signal))\b",
    re.IGNORECASE,
)

_NO_AUTH_CONFLICT_RE = re.compile(
    r"\b(?:without\s+(?:creating\s+an\s+account|login|logging\s+in|registering)|no\s+login|guest\s+checkout)\b",
    re.IGNORECASE,
)
_REQ_AUTH_CONFLICT_RE = re.compile(
    r"\b(?:must\s+(?:register|log\s*in|sign\s*up)|restricted\s+to\s+registered|members\s+only|login\s+required)\b",
    re.IGNORECASE,
)

_NO_PAYMENT_CONFLICT_RE = re.compile(
    r"\b(?:no\s+payments?|completely\s+free|free\s+community|no\s+online\s+payment)\b",
    re.IGNORECASE,
)
_REQ_PAYMENT_CONFLICT_RE = re.compile(
    r"\b(?:must\s+pay|pay\s+via\s+checkout|accept\s+(?:online\s+)?payments?|payment\s+required)\b",
    re.IGNORECASE,
)

_IF_OTHERWISE_RE = re.compile(
    r"^(?:(?P<subject>[^:;.!?]{3,80}?)\s*(?:depends\s+on\s+[^:;.!?]+)?:\s*)?"
    r"(?P<cond_clause>\bif\s+[^;]+?)"
    r"(?:;\s*(?:otherwise|else)|,\s*(?:otherwise|else))\s+"
    r"(?P<fallback>.+?)\.?$",
    re.IGNORECASE,
)
_DEPENDS_ON_RE = re.compile(
    r"^(?P<subject>[^.!?]{3,70}?)\s+"
    r"(?:depends\s+on|pending(?:\s+approval\s+(?:of|from))?|subject\s+to|contingent\s+on)\s+"
    r"(?P<dep>[^.!?]+)\.?$",
    re.IGNORECASE,
)

_NEGATED_FEATURE_RE = re.compile(
    r"(?:\b(?:skip|disable|omit|avoid|without|never|no|do\s+not|don'?t\s+(?:use|include|support|allow|enable))\s+|"
    r"\binstead\s+of\s+(?:(?:using|scanning|tapping|checking|relying\s+on)\s+)?)"
    r"(?P<feat>[a-z][a-z0-9\s/-]{2,80}?)(?=$|[,;.!?—–]|--|\s+(?:completely|because|since|so|for|on|use|with|scan|tap)\b)",
    re.IGNORECASE,
)
_AFFIRM_CUE_RE = re.compile(
    r"\b(?:must|should|need\s+to|needs?\s+to|require[sd]?|support|enable|allow|use|via|with|scan|tap|read|deploy|prefer|still\s+be\s+able|check[\s-]?in)\b",
    re.IGNORECASE,
)

_CONCEPT_EQUIVALENTS: dict[str, set[str]] = {
    "rfid_nfc": {"rfid", "uhf", "nfc", "wristband", "wristbands", "keycard", "fob", "iso"},
    "face_recognition": {"face", "facial", "recognition", "selfie", "camera"},
    "biometric": {"fingerprint", "thumbprint", "biometric", "biometrics"},
    "qr_barcode": {"qr", "qrcode", "barcode", "barcodes", "scanner"},
    "bluetooth_ble": {"bluetooth", "ble", "beacon", "beacons"},
    "gps_location": {"gps", "geofence", "geofencing", "location"},
    "sms_whatsapp": {"sms", "whatsapp"},
}

_DISTINCTIVE_TECH_TOKENS: set[str] = {
    "rfid", "uhf", "nfc", "facial", "selfie", "camera", "ocr",
    "fingerprint", "biometric", "biometrics", "qr", "qrcode", "barcode", "barcodes",
    "gps", "geofence", "bluetooth", "ble", "otp", "sso", "oauth",
    "sms", "whatsapp", "wristband", "wristbands", "csv", "excel", "webhook", "pdf",
}

_DESCRIPTIVE_MODIFIERS: set[str] = {
    "rugged", "waterproof", "industrial", "printed", "paper", "physical",
    "digital", "smart", "wireless", "mobile", "custom", "manual", "live",
    "heavy", "duty", "metal", "plastic", "adhesive", "basic",
    "simple", "standard", "existing", "legacy", "new", "old", "external",
}

_CONTAINER_NOUNS: set[str] = {
    "tag", "tags", "card", "cards", "badge", "badges", "sticker", "stickers",
    "label", "labels", "device", "devices", "scan", "scans", "system", "option", "method",
}

_WORKFLOW_CONTEXT_TOKENS: dict[str, set[str]] = {
    "attendance and check-in": {"attendance", "check", "checkin", "clock", "gate", "shift"},
    "user login and authentication": {"login", "signin", "auth", "authentication", "register", "password"},
    "payments and checkout": {"payment", "payments", "pay", "checkout", "billing", "invoice"},
    "notifications and alerts": {"notification", "notifications", "alert", "alerts", "notify"},
    "offline support": {"offline", "caching", "sync", "cellular", "internet"},
}

_RETRACTION_DIRECTIVE_RE = re.compile(
    r"\b(?:actually\s+)?(?:scratch|drop|cancel|remove|never\s*mind|forget\s+about)\b.*\b(?:from\s+v\d+|for\s+phase\s*\d+|completely)\b",
    re.IGNORECASE,
)

_ROLE_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("Hub managers", re.compile(r"\bhub\s+managers?\b", re.IGNORECASE)),
    ("Drivers", re.compile(r"\b(?:fleet\s+)?drivers?\b", re.IGNORECASE)),
    ("QA leads", re.compile(r"\bqa\s+leads?\b", re.IGNORECASE)),
    ("Admins", re.compile(r"\b(?:admins?|administrators?)\b", re.IGNORECASE)),
    ("Dispatchers", re.compile(r"\bdispatchers?\b", re.IGNORECASE)),
    ("Site engineers", re.compile(r"\b(?:site\s+)?engineers?\b", re.IGNORECASE)),
    ("Supervisors", re.compile(r"\b(?:site\s+)?supervisors?\b|\bforem[ae]n\b", re.IGNORECASE)),
    ("Inspectors", re.compile(r"\b(?:safety\s+)?inspectors?\b", re.IGNORECASE)),
    ("Safety leads", re.compile(r"\bsafety\s+(?:head|officer|lead)\b", re.IGNORECASE)),
    ("Workers", re.compile(r"\b(?:workers?|labou?rers?)\b", re.IGNORECASE)),
    ("Subcontractors", re.compile(r"\b(?:sub-?contractors?|contractors?)\b", re.IGNORECASE)),
    ("Executive leadership", re.compile(r"\b(?:vp|vice\s+president|site\s+head|ops\s+head|project\s+head|project\s+lead)\b", re.IGNORECASE)),
    ("Compliance officers", re.compile(r"\b(?:compliance\s+officers?|officers?)\b", re.IGNORECASE)),
    ("Managers", re.compile(r"\b(?:project\s+|site\s+)?managers?\b", re.IGNORECASE)),
    ("Customers", re.compile(r"\bcustomers?\b", re.IGNORECASE)),
    ("Clients", re.compile(r"\bclients?\b", re.IGNORECASE)),
    ("Students", re.compile(r"\bstudents?\b", re.IGNORECASE)),
    ("Faculty", re.compile(r"\bfaculty\b|\bteachers?\b", re.IGNORECASE)),
    ("Patients", re.compile(r"\bpatients?\b", re.IGNORECASE)),
    ("Doctors", re.compile(r"\bdoctors?\b|\bphysicians?\b", re.IGNORECASE)),
    ("Staff", re.compile(r"\bstaff\b|\boperators?\b", re.IGNORECASE)),
    ("Vendors", re.compile(r"\bvendors?\b|\bsuppliers?\b", re.IGNORECASE)),
]

_STOP_WORDS = {
    "the", "a", "an", "to", "for", "of", "and", "or", "in", "on", "is", "are",
    "be", "should", "must", "can", "will", "with", "from", "by", "at", "as",
    "that", "this", "it", "our", "their", "we", "they", "if", "when", "then",
    "only", "completely", "still", "able",
}


def _clip_quote(text: str, max_len: int = 115) -> str:
    """Shorten a quote cleanly for question readability without breaking words."""
    clean = re.sub(
        r"^(?:wait|actually|sorry|also)\b\s*[—–\-:,;]*\s*",
        "",
        text.strip(),
        flags=re.IGNORECASE,
    )
    clean = re.sub(
        r"^(?:for\s+the\s+[^,]+,|for\s+daily\s+[^,]+,|with\s+[^;]{1,60}[;,])\s*",
        "",
        clean,
        flags=re.IGNORECASE,
    )
    clean = re.sub(r"\s+", " ", clean).strip(" .,;:!?\"'")
    if len(clean) <= max_len:
        return clean
    cutoff = clean[: max_len - 3].rsplit(" ", 1)[0]
    return f"{cutoff or clean[: max_len - 3]}..."


def _is_retracted_text(text: str, retracted_features: list[str] | None) -> bool:
    if not retracted_features:
        return False
    lower = text.lower()
    for feat in retracted_features:
        f_clean = (feat or "").strip().lower()
        if not f_clean or len(f_clean) < 3:
            continue
        if re.search(rf"\b{re.escape(f_clean)}\b", lower):
            return True
    return False


def _to_entries(items: list[str] | list[dict[str, Any]]) -> list[dict[str, str]]:
    entries: list[dict[str, str]] = []
    for item in items or []:
        if isinstance(item, dict):
            text = str(item.get("text") or item.get("statement") or item.get("normalized_sentence") or "").strip()
            src = str(item.get("source_sentence") or item.get("original_sentence") or text).strip()
        else:
            text = str(item).strip()
            src = text
        if text:
            entries.append({"text": text, "source": src})
    return entries


def _first_matching_entry(
    entries: list[dict[str, str]],
    pattern: re.Pattern[str],
    exclude_pattern: re.Pattern[str] | None = None,
) -> dict[str, str] | None:
    for entry in entries:
        if exclude_pattern and exclude_pattern.search(entry["text"]):
            continue
        if pattern.search(entry["text"]):
            return entry
    return None


def _tokens_and_concepts(text: str) -> tuple[set[str], set[str]]:
    tokens = {
        tok
        for tok in re.findall(r"[a-z0-9]+", text.lower())
        if tok not in _STOP_WORDS and tok not in _DESCRIPTIVE_MODIFIERS and len(tok) > 1
    }
    concepts = {
        cname
        for cname, keywords in _CONCEPT_EQUIVALENTS.items()
        if tokens & keywords
    }
    return tokens, concepts


def _extract_polarity_parts(text: str) -> dict[str, Any]:
    """Split a statement into explicit negated spans and preferred/affirmative remainder."""
    negated_phrases: list[str] = []
    pos_text = text
    for m in reversed(list(_NEGATED_FEATURE_RE.finditer(text))):
        feat = m.group("feat").strip(" .,!?—–-")
        if feat:
            negated_phrases.append(feat)
        pos_text = (pos_text[: m.start()] + " " + pos_text[m.end():]).strip()

    neg_joined = " ".join(negated_phrases)
    neg_tokens, neg_concepts = _tokens_and_concepts(neg_joined)
    pos_tokens, pos_concepts = _tokens_and_concepts(pos_text)
    all_tokens, _ = _tokens_and_concepts(text)
    return {
        "neg_phrases": list(reversed(negated_phrases)),
        "neg_tokens": neg_tokens,
        "neg_concepts": neg_concepts,
        "pos_text": re.sub(r"\s+", " ", pos_text).strip(" .,;:!?—–-"),
        "pos_tokens": pos_tokens,
        "pos_concepts": pos_concepts,
        "all_tokens": all_tokens,
        "has_affirm": bool(_AFFIRM_CUE_RE.search(pos_text)),
    }


def detect_named_roles(text: str) -> list[str]:
    """Return distinct operational/user roles explicitly named in the brief."""
    if not text:
        return []
    found: list[str] = []
    for label, pattern in _ROLE_PATTERNS:
        if pattern.search(text):
            found.append(label)
    return found


def detect_contradictions(
    clause_or_sentence_items: list[str] | list[dict[str, Any]],
    retracted_features: list[str] | None = None,
) -> list[dict[str, Any]]:
    """Detect conflicting statements across active non-retracted brief items."""
    raw_entries = _to_entries(clause_or_sentence_items)
    entries = [
        e
        for e in raw_entries
        if not _RETRACTION_DIRECTIVE_RE.search(e["text"])
        and not _is_retracted_text(e["text"], retracted_features)
    ]
    if len(entries) < 2:
        return []

    contradictions: list[dict[str, Any]] = []
    covered_topics: set[str] = set()

    # 1. Offline storage / connectivity contradiction
    neg_offline_entry = _first_matching_entry(entries, _NO_OFFLINE_CONFLICT_RE)
    pos_offline_entry = _first_matching_entry(entries, _REQ_OFFLINE_CONFLICT_RE, exclude_pattern=_NO_OFFLINE_CONFLICT_RE)
    if neg_offline_entry and pos_offline_entry:
        neg_offline = _clip_quote(neg_offline_entry["text"])
        pos_offline = _clip_quote(pos_offline_entry["text"])
        covered_topics.add("offline support")
        contradictions.append(
            {
                "topic": "offline support",
                "quote_a": neg_offline,
                "quote_b": pos_offline,
                "covered_sources": [neg_offline_entry["source"], pos_offline_entry["source"]],
                "reason": f"Brief contains conflicting statements on offline support ('{neg_offline}' vs. '{pos_offline}').",
                "question": (
                    f"Your brief has conflicting notes on offline support ('{neg_offline}' vs. '{pos_offline}'). "
                    "Should the app support offline queuing and sync?"
                ),
                "field_type": "Single choice",
                "options": [
                    "Yes, support offline queuing and sync",
                    "No, require live internet connection only",
                    "Offline mode for core field actions only",
                    "Not sure yet",
                    "Other",
                ],
                "priority": "High",
            }
        )

    # 2. User authentication contradiction
    neg_auth_entry = _first_matching_entry(entries, _NO_AUTH_CONFLICT_RE)
    pos_auth_entry = _first_matching_entry(entries, _REQ_AUTH_CONFLICT_RE)
    if neg_auth_entry and pos_auth_entry:
        neg_auth = _clip_quote(neg_auth_entry["text"])
        pos_auth = _clip_quote(pos_auth_entry["text"])
        covered_topics.add("user login")
        contradictions.append(
            {
                "topic": "user login",
                "quote_a": neg_auth,
                "quote_b": pos_auth,
                "covered_sources": [neg_auth_entry["source"], pos_auth_entry["source"]],
                "reason": f"Brief contains conflicting rules for user login ('{neg_auth}' vs. '{pos_auth}').",
                "question": (
                    f"Your brief has conflicting notes on user login ('{neg_auth}' vs. '{pos_auth}'). "
                    "Should users be required to sign in?"
                ),
                "field_type": "Single choice",
                "options": [
                    "Yes, login required for users",
                    "Allow guest access without login",
                    "Optional login (guest access + registered accounts)",
                    "Not sure yet",
                    "Other",
                ],
                "priority": "High",
            }
        )

    # 3. Payment contradiction
    neg_pay_entry = _first_matching_entry(entries, _NO_PAYMENT_CONFLICT_RE)
    pos_pay_entry = _first_matching_entry(entries, _REQ_PAYMENT_CONFLICT_RE)
    if neg_pay_entry and pos_pay_entry:
        neg_pay = _clip_quote(neg_pay_entry["text"])
        pos_pay = _clip_quote(pos_pay_entry["text"])
        covered_topics.add("payments")
        contradictions.append(
            {
                "topic": "payments",
                "quote_a": neg_pay,
                "quote_b": pos_pay,
                "covered_sources": [neg_pay_entry["source"], pos_pay_entry["source"]],
                "reason": f"Brief contains conflicting rules on payments ('{neg_pay}' vs. '{pos_pay}').",
                "question": (
                    f"Your brief has conflicting notes on payments ('{neg_pay}' vs. '{pos_pay}'). "
                    "Should online payments be enabled?"
                ),
                "field_type": "Single choice",
                "options": [
                    "Yes, enable online payments",
                    "No, keep workflows free without payment",
                    "Not sure yet",
                    "Other",
                ],
                "priority": "High",
            }
        )

    # 4. General opposite-polarity & replacement-reversal conflicts
    polarity_info = [_extract_polarity_parts(e["text"]) for e in entries]
    for idx, entry in enumerate(entries):
        text = entry["text"]
        if (
            _NO_OFFLINE_CONFLICT_RE.search(text)
            or _NO_AUTH_CONFLICT_RE.search(text)
            or _NO_PAYMENT_CONFLICT_RE.search(text)
        ):
            continue
        pol_a = polarity_info[idx]
        if not pol_a["neg_phrases"]:
            continue

        for jdx, other in enumerate(entries):
            if idx == jdx:
                continue
            if entry["source"] == other["source"]:
                continue
            pol_b = polarity_info[jdx]
            if not pol_b["has_affirm"]:
                continue

            # Check forward reversal: Entry A negates/skips <A>, Entry B prefers/requires <A'>
            shared_concepts_ab = pol_a["neg_concepts"] & pol_b["pos_concepts"]
            shared_tokens_ab = pol_a["neg_tokens"] & pol_b["pos_tokens"]
            shared_distinctive_ab = shared_tokens_ab & _DISTINCTIVE_TECH_TOKENS
            shared_noncontainer_ab = shared_tokens_ab - _CONTAINER_NOUNS

            # Check symmetric reversal: Entry A prefers <B>, Entry B negates <B'> ("instead of <B'>")
            shared_concepts_ba = pol_a["pos_concepts"] & pol_b["neg_concepts"]
            shared_tokens_ba = pol_a["pos_tokens"] & pol_b["neg_tokens"]
            shared_distinctive_ba = shared_tokens_ba & _DISTINCTIVE_TECH_TOKENS
            shared_noncontainer_ba = shared_tokens_ba - _CONTAINER_NOUNS

            has_symmetric_nonstop = bool(shared_noncontainer_ab and shared_noncontainer_ba)
            has_reversal = bool(
                shared_concepts_ab
                or shared_concepts_ba
                or shared_distinctive_ab
                or shared_distinctive_ba
                or has_symmetric_nonstop
                or len(shared_noncontainer_ab) >= 2
            )
            if not has_reversal:
                continue

            # Derive descriptive workflow topic and dedup key
            shared_all = pol_a["all_tokens"] & pol_b["all_tokens"]
            workflow_topic = next(
                (label for label, kw_set in _WORKFLOW_CONTEXT_TOKENS.items() if shared_all & kw_set),
                None,
            )
            conflict_sig = workflow_topic or " ".join(
                sorted(
                    shared_concepts_ab
                    | shared_concepts_ba
                    | shared_noncontainer_ab
                    | shared_noncontainer_ba
                )
            )
            if conflict_sig in covered_topics:
                continue
            covered_topics.add(conflict_sig)

            neg_a_feat = pol_a["neg_phrases"][0]
            neg_b_feat = pol_b["neg_phrases"][0] if pol_b["neg_phrases"] else ""
            topic_label = workflow_topic or (
                f"{_clip_quote(neg_a_feat, 32)} vs. {_clip_quote(neg_b_feat, 32)}"
                if neg_b_feat
                else neg_a_feat
            )
            qa = _clip_quote(text)
            qb = _clip_quote(other["text"])

            # Concrete choice labels when two opposing alternatives exist
            if pol_b["neg_phrases"]:
                def _short_pref(pos_txt: str, fallback: str) -> str:
                    m_pref = re.search(
                        r"\b(?:use|using|with|via|prefer|scan|tap)\s+([a-z0-9][a-z0-9\s/-]{2,45})",
                        pos_txt,
                        re.IGNORECASE,
                    )
                    cand = m_pref.group(1) if m_pref else fallback
                    return _clip_quote(cand, 42)

                pref_a_opt = _short_pref(pol_a["pos_text"], neg_b_feat)
                pref_b_opt = _short_pref(pol_b["pos_text"], neg_a_feat)
                options = [
                    f"Use {pref_a_opt}",
                    f"Use {pref_b_opt}",
                    "Support both options",
                    "Not sure yet",
                    "Other",
                ]
                q_prompt = (
                    f"Your brief has conflicting notes on {topic_label} ('{qa}' vs. '{qb}'). "
                    "Which approach should v1 use?"
                )
            else:
                options = [
                    f"Yes, support {neg_a_feat} in v1",
                    f"No, exclude {neg_a_feat} from v1",
                    "Defer to Phase 2",
                    "Not sure yet",
                    "Other",
                ]
                q_prompt = (
                    f"Your brief has conflicting notes on {topic_label} ('{qa}' vs. '{qb}'). "
                    f"Should {neg_a_feat} be included in v1?"
                )

            contradictions.append(
                {
                    "topic": topic_label,
                    "quote_a": qa,
                    "quote_b": qb,
                    "covered_sources": [entry["source"], other["source"]],
                    "reason": f"Conflicting statements on {topic_label} ('{qa}' vs. '{qb}').",
                    "question": q_prompt,
                    "field_type": "Single choice",
                    "options": options,
                    "priority": "High",
                }
            )
            break

    return contradictions


def detect_conditional_dependencies(
    sentences: list[str],
    retracted_features: list[str] | None = None,
) -> list[dict[str, Any]]:
    """Detect conditional branches and external vendor/approval dependencies in sentences."""
    deps: list[dict[str, Any]] = []
    seen_topics: set[str] = set()

    for raw_sent in sentences or []:
        sent = (raw_sent or "").strip()
        if not sent or _is_retracted_text(sent, retracted_features):
            continue

        m_if = _IF_OTHERWISE_RE.match(sent)
        if m_if:
            subj = (m_if.group("subject") or "").strip(" :,-")
            # Strip trailing "depends on ..." from subject label if present
            subj_clean = re.sub(r"\s+depends\s+on\b.*$", "", subj, flags=re.IGNORECASE).strip()
            topic = subj_clean or "this conditional integration"
            topic_key = topic.lower()
            if topic_key in seen_topics:
                continue
            seen_topics.add(topic_key)

            cond_clip = _clip_quote(m_if.group("cond_clause"), max_len=65)
            fallback_clip = _clip_quote(m_if.group("fallback"), max_len=65)
            # Clean concise fallback option label
            fallback_opt = re.sub(
                r"^(?:we\s+will\s+|start\s+with\s+|use\s+)",
                "",
                fallback_clip,
                flags=re.IGNORECASE,
            ).strip()
            fallback_opt_short = _clip_quote(fallback_opt, max_len=48)

            deps.append(
                {
                    "topic": topic,
                    "condition_quote": cond_clip,
                    "fallback_quote": fallback_clip,
                    "source_sentence": sent,
                    "reason": (
                        f"{topic} depends on a conditional approval/path ('{cond_clip}') "
                        f"with fallback ('{fallback_clip}') that must be confirmed for v1."
                    ),
                    "question": (
                        f"For {topic} ('{cond_clip}' vs. fallback '{fallback_clip}'), "
                        "which path should we lock as the v1 baseline?"
                    ),
                    "field_type": "Single choice",
                    "options": [
                        "Plan v1 around primary integration (if approved on schedule)",
                        f"Lock fallback for v1 ({fallback_opt_short})",
                        "Ship fallback in v1 and add live toggle in Phase 2",
                        "Not sure yet",
                        "Other",
                    ],
                    "priority": "High",
                }
            )
            continue

        m_dep = _DEPENDS_ON_RE.match(sent)
        if m_dep:
            subj = m_dep.group("subject").strip(" :,-")
            dep_clip = _clip_quote(m_dep.group("dep"), max_len=65)
            topic = subj or "this external dependency"
            topic_key = topic.lower()
            if topic_key in seen_topics:
                continue
            seen_topics.add(topic_key)
            deps.append(
                {
                    "topic": topic,
                    "condition_quote": dep_clip,
                    "fallback_quote": None,
                    "source_sentence": sent,
                    "reason": f"{topic} has an external dependency ('{dep_clip}') that affects v1 delivery.",
                    "question": (
                        f"'{topic}' depends on '{dep_clip}'. "
                        "Should v1 wait for this dependency or launch with a fallback workflow?"
                    ),
                    "field_type": "Single choice",
                    "options": [
                        "Include in v1 once dependency is ready",
                        "Launch v1 with a manual fallback and add later",
                        "Not sure yet",
                        "Other",
                    ],
                    "priority": "High",
                }
            )

    return deps
