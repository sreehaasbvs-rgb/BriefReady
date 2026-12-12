import re
from typing import Any

from app.extraction.conflicts import (
    detect_conditional_dependencies,
    detect_contradictions,
    detect_named_roles,
)

_CLAUSE_SPLIT_PATTERN = re.compile(
    r"\s*;\s*"
    r"|\s*—\s*"
    r"|\s+(?:–|--)\s+"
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


_RETRACTION_ALIASES: dict[str, tuple[str, ...]] = {
    "cod": ("cash on delivery", "cod"),
    "cash on delivery": ("cash on delivery", "cod"),
    "ios": ("ios app", "ios mobile app", "ios"),
    "ios app": ("ios app", "ios mobile app", "ios"),
    "android": ("android app", "android mobile app", "android"),
    "android app": ("android app", "android mobile app", "android"),
    "sms": ("sms notifications", "sms alerts", "sms"),
    "whatsapp": ("whatsapp tracking", "whatsapp notifications", "whatsapp alerts", "whatsapp"),
    "upi": ("upi payments", "upi"),
}

_RETRACTION_FILLER_TOKENS = _STOP_WORDS | {
    "support", "include", "add", "build", "have", "has", "provide", "allow",
    "enable", "use", "using", "pay", "customers", "users", "system", "platform",
    "we", "i", "please", "now", "just", "feature", "option",
}

_SORRY_CHANGE_RE = re.compile(
    r"^(?:sorry,?\s*(?:actually\s+)?change\s+that|actually,?\s*change\s+that|"
    r"wait,?\s*change\s+that|scratch\s+that|never\s*mind|actually|sorry|wait)\b[,;:\-–—\s]*",
    re.IGNORECASE,
)
_INSTEAD_OF_RE = re.compile(
    r"\binstead\s+of\s+(?P<target>[a-z0-9][a-z0-9\s/-]{0,95}?)(?=$|[,;.!?—–]|--|\s+(?:we|use|support|build|keep|only|just|do|add|focus|please|for\s+phase|for\s+v\d+|from\s+v\d+)\b)",
    re.IGNORECASE,
)
_EXPLICIT_DROP_RE = re.compile(
    r"(?:^|\b)(?:scratch|skip|drop|remove|cancel|exclude|forget(?:\s+about)?|never\s*mind(?:\s+on)?|"
    r"don'?t\s+(?:need|want|include|add)|do\s+not\s+(?:need|want|include|add)|no\s+more|\bno)\s+"
    r"(?:(?:the|an?)\s+)?(?P<target>[a-z0-9][a-z0-9\s/-]{0,95}?)"
    r"(?=$|[,;.!?—–]|--|\s+(?:for\s+(?:now|phase\s*\d+|v\d+)|from\s+(?:v\d+|phase\s*\d+|initial)|"
    r"completely|entirely|altogether|please|instead|only|anyway|right\s+now|and\b|but\b|use\b|just\b|focus\b|so\b))",
    re.IGNORECASE,
)
_TRAILING_DROP_RE = re.compile(
    r"(?:^|\b)(?:(?:the|an?)\s+)?(?P<target>[a-z0-9][a-z0-9\s/-]{1,95}?)\s+"
    r"(?:is\s+|are\s+)?(?:not\s+needed|cancelled|canceled|dropped|skipped|removed|out\s+of\s+scope)(?=$|[,;.!?—–]|--)",
    re.IGNORECASE,
)
_REGIONAL_NEGATED_TARGET_RE = re.compile(
    r"^The system must not include\s+(?P<target>.+?)\.?$",
    re.IGNORECASE,
)
_CONVERSATIONAL_SIGNOFF_RE = re.compile(
    r"^(?:wait|actually|sorry|hold\s+on|well|anyway|noted|agreed|sure|right|understood|"
    r"(?:fair|good|great)\s+point(?:\s+[A-Za-z]+)?|"
    r"(?:good|nice|great)\s+catch(?:\s+[A-Za-z]+)?|"
    r"let'?s\s+get\s+(?:this\s+moving|started)(?:\s+asap)?|"
    r"sounds\s+good|got\s+it|makes\s+sense|thanks(?:\s+(?:team|all|everyone|[A-Za-z]+))?)"
    r"(?:[,!.\s]+(?:wait|actually|sorry|well|noted|agreed|sure|right|thanks))?[,!.\s]*$",
    re.IGNORECASE,
)
_META_INTRO_PREFIX_RE = re.compile(
    r"^(?:sharing\s+(?:[a-z]+\s+){0,2}(?:notes|minutes|updates?|summary|recap)\s+from\s+(?:our|the|a)\s+[^.!?\n]{1,60}?\bfor\s+(?:the\s+)?|"
    r"here\s+(?:are|is)\s+(?:[a-z]+\s+){0,2}(?:notes|minutes|recap)\s+(?:from|for)\s+[^.!?\n]{1,60}?[:,—–-]\s*|"
    r"following\s+up\s+on\s+[^.!?\n]{1,60}?[:,—–-]\s*)",
    re.IGNORECASE,
)
_CONVERSATIONAL_LEAD_IN_RE = re.compile(
    r"^(?:also\s+add\s+|we\s+also\s+need\s+(?:to\s+)?|also\s+we\s+(?:want|need)\s+(?:to\s+)?|in\s+addition,?\s+)",
    re.IGNORECASE,
)
_DELIVERABLE_OR_ACTION_RE = re.compile(
    r"\b(?:dashboard|portal|pwa|app|application|website|platform|system|tool|tracker|module|api|database|"
    r"build|create|need|want|must|should|require|allow|support|track|log|scan|check|upload|download|send|notify)\b",
    re.IGNORECASE,
)


def _clean_target_phrase(target: str) -> str:
    clean = re.sub(r"^(?:the|an?)\s+", "", target.strip(), flags=re.IGNORECASE)
    return re.sub(r"\s+", " ", clean).strip(" .,!?—–-").lower()


def _target_fuzzy_pattern(variant: str) -> re.Pattern[str] | None:
    """Build a matcher allowing an intervening qualifier noun (e.g. 'drone-delivery dispatch tracker')
    and singular/plural trailing 's' on domain terms >= 4 chars."""
    words = [w for w in re.split(r"[\s-]+", variant.strip()) if w]
    if not words:
        return None
    if len(words) == 1:
        w = words[0]
        if len(w) >= 5 and w.endswith("s"):
            stem = re.escape(w[:-1])
            return re.compile(rf"\b{stem}s?(?:-[a-z0-9]+)*\b", re.IGNORECASE)
        return re.compile(rf"\b{re.escape(w)}\b", re.IGNORECASE)
    # Multi-word / hyphenated phrase: allow optional single intervening qualifier before last token
    parts = [re.escape(w) for w in words]
    middle = r"[\s-]+".join(parts[:-1]) + rf"[\s-]+(?:[a-z0-9]+[\s-]+)?{parts[-1]}s?"
    return re.compile(rf"\b{middle}\b", re.IGNORECASE)


def _expand_retraction_variants(target: str) -> list[str]:
    clean = _clean_target_phrase(target)
    if not clean:
        return []
    variants = list(_RETRACTION_ALIASES.get(clean, (clean,)))
    for base, aliases in _RETRACTION_ALIASES.items():
        if clean == base or clean in aliases:
            for a in aliases:
                if a not in variants:
                    variants.append(a)
    if clean not in variants:
        variants.append(clean)
    if len(clean) >= 5 and clean.endswith("s") and " " not in clean:
        singular = clean[:-1]
        if singular not in variants:
            variants.append(singular)
    return sorted(set(variants), key=len, reverse=True)


def _matches_any_variant(text: str, variants: list[str]) -> bool:
    text_tokens = _content_tokens(text)
    for v in variants:
        if re.search(rf"\b{re.escape(v)}\b", text, re.IGNORECASE):
            return True
        pat = _target_fuzzy_pattern(v)
        if pat and pat.search(text):
            return True
        v_tokens = _content_tokens(v)
        if len(v_tokens) >= 2 and text_tokens:
            overlap = len(v_tokens & text_tokens)
            if v_tokens.issubset(text_tokens) or (overlap >= 2 and overlap / len(v_tokens) >= 0.6):
                return True
    return False


_COMPOUND_BRANCH_SPLIT_RE = re.compile(
    r",?\s+\band\b\s+(?=(?:an?|the)\s+[a-z0-9(])",
    re.IGNORECASE,
)


def _strip_conversational_lead_in(text: str) -> str:
    stripped = text.strip()
    if not _CONVERSATIONAL_LEAD_IN_RE.match(stripped):
        return stripped
    cleaned = _CONVERSATIONAL_LEAD_IN_RE.sub("", stripped).strip()
    if not cleaned:
        return stripped
    # If lead-in removal leaves leading bare article before noun phrase (e.g. "a vehicle-to-grid..."), trim article cleanly
    cleaned = re.sub(r"^(?:a|an)\s+(?=[a-z0-9(])", "", cleaned, flags=re.IGNORECASE).strip()
    if cleaned and cleaned[0].islower():
        cleaned = cleaned[0].upper() + cleaned[1:]
    return cleaned


def _remove_feature_phrase(text: str, variants: list[str]) -> str:
    # Check compound "X and a/an Y" feature branches first so retracting X preserves Y intact
    branches = _COMPOUND_BRANCH_SPLIT_RE.split(text.strip())
    if len(branches) > 1:
        kept_branches = [b.strip() for b in branches if b.strip() and not _matches_any_variant(b, variants)]
        if 0 < len(kept_branches) < len(branches):
            if len(kept_branches) == 1:
                return _strip_conversational_lead_in(kept_branches[0]).strip(" ,;-–—")
            rejoined = ", ".join(kept_branches[:-1]) + " and " + kept_branches[-1]
            return _strip_conversational_lead_in(rejoined).strip(" ,;-–—")
        if len(kept_branches) == 0:
            return ""

    updated = text
    for v in variants:
        esc = re.escape(v)
        pat = _target_fuzzy_pattern(v)
        core = pat.pattern if pat else rf"\b{esc}\b"
        updated = re.sub(
            rf"(?:,\s*)?\b(?:and|or|plus)\s+(?:(?:a|an|the)\s+)?{core}(?:\s+(?:app|apps|option|feature))?(?:\s+for\s+(?:[a-z0-9]+\s+){{1,3}})?\b",
            "",
            updated,
            flags=re.IGNORECASE,
        )
        updated = re.sub(
            rf"\b(?:(?:a|an|the)\s+)?{core}(?:\s+(?:app|apps|option|feature))?(?:\s+for\s+(?:the\s+)?(?:[a-z0-9]+\s+){{1,3}}?)?\s*(?:,|/|\band\b|\bor\b)\s*",
            "",
            updated,
            flags=re.IGNORECASE,
        )
        updated = re.sub(
            rf"\b(?:(?:a|an|the)\s+)?{core}(?:\s+(?:app|apps|option|feature))?\b",
            "",
            updated,
            flags=re.IGNORECASE,
        )
    updated = re.sub(r"\s{2,}", " ", updated)
    updated = re.sub(r"\s+([,.!?;:])", r"\1", updated)
    updated = re.sub(r",\s*,+", ",", updated)
    updated = re.sub(r"^\s*[,;:\-–—]+\s*", "", updated)
    updated = re.sub(r"\b(?:and|or|via|with|for)\s*([.!?,;:]|$)", r"\1", updated, flags=re.IGNORECASE)
    return re.sub(r"\s+", " ", updated).strip(" ,;-–—")


def _has_meaningful_remainder(text: str) -> bool:
    tokens = [
        tok for tok in re.findall(r"[a-z0-9]+", text.lower())
        if tok not in _RETRACTION_FILLER_TOKENS and len(tok) > 1
    ]
    return bool(tokens)


def _matches_prior_or_retracted(
    variants: list[str],
    prior_texts: list[str],
    retracted_features: list[str] | None = None,
) -> bool:
    if any(_matches_any_variant(prev, variants) for prev in prior_texts):
        return True
    for prev_rf in retracted_features or []:
        if _matches_any_variant(prev_rf, variants) or any(
            _matches_any_variant(v, [prev_rf]) for v in variants
        ):
            return True
    return False


def _extract_retraction_info(
    clause: str,
    prior_texts: list[str],
    retracted_features: list[str] | None = None,
) -> tuple[list[str], str]:
    """Identify retracted feature targets in clause and any surviving positive override text."""
    working = clause.strip()
    targets: list[str] = []

    had_sorry_cue = bool(_SORRY_CHANGE_RE.match(working))
    if had_sorry_cue:
        working = _SORRY_CHANGE_RE.sub("", working).strip(" ,;:-–—")

    # 1. Normalized regional negation ("The system must not include <X>.") only retracts if X appeared earlier
    reg_match = _REGIONAL_NEGATED_TARGET_RE.match(clause.strip())
    if reg_match:
        cand = reg_match.group("target").strip(" .,!?")
        variants = _expand_retraction_variants(cand)
        if _matches_prior_or_retracted(variants, prior_texts, retracted_features):
            return variants, ""
        return [], clause

    # 2. Explicit "instead of <X>" retracts ONLY when paired with a self-correction/change-mind cue
    # (otherwise bare "must use A instead of B" after "skip A" is a contradiction, not a scope retraction)
    if had_sorry_cue:
        for m in list(_INSTEAD_OF_RE.finditer(working)):
            cand = m.group("target").strip(" .,!?")
            variants = _expand_retraction_variants(cand)
            if variants and _matches_prior_or_retracted(variants, prior_texts, retracted_features):
                targets.extend(variants)
                working = (working[: m.start()] + " " + working[m.end():]).strip()

    # 3. Explicit skip/drop/remove/cancel/no <X>
    for m in list(_EXPLICIT_DROP_RE.finditer(working)):
        cand = m.group("target").strip(" .,!?")
        variants = _expand_retraction_variants(cand)
        if variants and _matches_prior_or_retracted(variants, prior_texts, retracted_features):
            targets.extend(variants)
            working = (working[: m.start()] + " " + working[m.end():]).strip()

    # 4. Trailing "<X> not needed / cancelled / dropped"
    for m in list(_TRAILING_DROP_RE.finditer(working)):
        cand = m.group("target").strip(" .,!?")
        variants = _expand_retraction_variants(cand)
        if variants and _matches_prior_or_retracted(variants, prior_texts, retracted_features):
            targets.extend(variants)
            working = (working[: m.start()] + " " + working[m.end():]).strip()

    # 5. Implicit "only <replacement>" / "<replacement> instead" overrides across known domain pairs
    lower_work = working.lower()
    if had_sorry_cue or "instead" in lower_work or re.search(r"\bonly\b", lower_work):
        implicit_pairs = [
            (r"\b(?:only\s+android|android\s+only|android\s+instead)\b", "ios"),
            (r"\b(?:only\s+ios|ios\s+only|ios\s+instead)\b", "android"),
            (r"\b(?:only\s+upi|upi\s+only|online\s+payments?\s+only|only\s+online)\b", "cash on delivery"),
        ]
        for pat, retract_target in implicit_pairs:
            if re.search(pat, lower_work):
                variants = _expand_retraction_variants(retract_target)
                if any(_matches_any_variant(prev, variants) for prev in prior_texts):
                    targets.extend(variants)

    if not targets:
        return [], clause

    unique_targets = list(dict.fromkeys(targets))
    cleaned_remainder = re.sub(
        r"\b(?:for\s+(?:now|phase\s*\d+|v\d+)|from\s+(?:v\d+|phase\s*\d+|initial)|"
        r"phase\s*\d+|v\d+|completely|entirely|altogether|instead|right\s+now)\b",
        "",
        working,
        flags=re.IGNORECASE,
    )
    # Strip dangling rationale fragment joined with ", so <retraction>" (e.g. "DGCA approvals are stuck, so.")
    cleaned_remainder = re.sub(
        r"(?:^|,\s*)[^,]*,\s*so[.\s]*$",
        "",
        cleaned_remainder,
        flags=re.IGNORECASE,
    )
    cleaned_remainder = re.sub(r"^[,;:\-–—\s]*(?:and|but|so|use)\s+", "", cleaned_remainder, flags=re.IGNORECASE)
    cleaned_remainder = re.sub(r"\s+", " ", cleaned_remainder).strip(" ,;:-–—")
    if not _has_meaningful_remainder(cleaned_remainder):
        cleaned_remainder = ""
    return unique_targets, cleaned_remainder


def _resolve_mid_thread_reversals(
    clause_entries: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[str]]:
    """Apply sequential mid-thread retractions/overrides across chat clauses."""
    active: list[dict[str, Any]] = []
    retracted_features: list[str] = []

    for entry in clause_entries:
        prior_texts = [a["clause"] for a in active]
        targets, remainder = _extract_retraction_info(entry["clause"], prior_texts, retracted_features)
        if targets:
            for t in targets:
                if t not in retracted_features:
                    retracted_features.append(t)
            updated_active: list[dict[str, Any]] = []
            for prev in active:
                if _matches_any_variant(prev["clause"], targets):
                    trimmed = _remove_feature_phrase(prev["clause"], targets)
                    if trimmed and _has_meaningful_remainder(trimmed):
                        if prev["clause"].rstrip().endswith(".") and not trimmed.endswith((".", "!", "?")):
                            trimmed += "."
                        prev_copy = dict(prev)
                        prev_copy["clause"] = trimmed
                        updated_active.append(prev_copy)
                else:
                    updated_active.append(prev)
            active = updated_active

            if remainder:
                # If positive replacement only names a single word (e.g. "only UPI") already inside kept active clauses,
                # preserve it only if it adds new information
                rem_entry = dict(entry)
                rem_entry["clause"] = remainder
                active.append(rem_entry)
        else:
            active.append(entry)

    return active, retracted_features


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

    raw_clauses: list[dict[str, Any]] = []
    for rec in sentence_records:
        orig_sentence = str(rec.get("original_sentence") or "").strip()
        norm_sentence = str(rec.get("normalized_sentence") or orig_sentence).strip()
        if not orig_sentence or not norm_sentence:
            continue
        for clause in _split_clauses(norm_sentence):
            raw_clauses.append(
                {
                    "clause": clause,
                    "source_sentence": orig_sentence,
                    "rec": rec,
                }
            )

    resolved_clauses, retracted_features = _resolve_mid_thread_reversals(raw_clauses)

    requirements: list[dict[str, Any]] = []
    seen_statements: set[str] = set()
    seen_token_sets: list[set[str]] = []

    for item in resolved_clauses:
        clause = item["clause"]
        orig_sentence = item["source_sentence"]
        rec = item["rec"]

        stripped_clause = clause.strip()
        if _CONVERSATIONAL_SIGNOFF_RE.fullmatch(stripped_clause):
            continue
        # Filter pure meeting-framing / meta-intro lines that mention only project title without deliverables/actions
        if _META_INTRO_PREFIX_RE.match(stripped_clause):
            meta_remainder = _META_INTRO_PREFIX_RE.sub("", stripped_clause).strip(" .,!?")
            if not _DELIVERABLE_OR_ACTION_RE.search(meta_remainder):
                continue

        # Strip conversational lead-in filler (e.g. "Also add ", "We also need ") while preserving evidence
        clause = _strip_conversational_lead_in(clause)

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

    active_norm_sentences = [
        str(rec.get("normalized_sentence") or rec.get("original_sentence") or "").strip()
        for rec in sentence_records
        if str(rec.get("normalized_sentence") or rec.get("original_sentence") or "").strip()
    ]
    contradictions = detect_contradictions(
        [
            {"text": s, "source_sentence": str(rec.get("original_sentence") or s)}
            for rec, s in zip(sentence_records, active_norm_sentences)
            if s
        ]
        or requirements,
        retracted_features,
    )
    conditional_dependencies = detect_conditional_dependencies(
        active_norm_sentences, retracted_features
    )
    named_roles = detect_named_roles(
        "\n".join(str(r.get("statement") or "") for r in requirements)
    )

    result: dict[str, Any] = {
        "original_text": original_text,
        "requirements": requirements,
        "total_requirements": len(requirements),
    }
    if retracted_features:
        result["retracted_features"] = retracted_features
    if contradictions:
        result["contradictions"] = contradictions
    if conditional_dependencies:
        result["conditional_dependencies"] = conditional_dependencies
    if named_roles:
        result["named_roles"] = named_roles
    return result
