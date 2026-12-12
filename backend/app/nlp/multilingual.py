import re
import unicodedata
from typing import Any, Protocol

from app.nlp.indian_languages import LANGUAGE_BY_CODE, SCHEDULED_INDIAN_LANGUAGES, LanguageSpec

# Chat line prefixes like "[10:24] Client:", "[10:14 AM, 12/11/2026] Karthik (Ops Head):", "Client:", "- "
_BRACKET_TIMESTAMP = (
    r"\[\s*"
    r"(?:\d{1,4}[-/.]\d{1,2}[-/.]\d{1,4},?\s*)?"
    r"\d{1,2}:\d{2}(?::\d{2})?\s*(?:AM|PM|am|pm)?"
    r"(?:\s*,\s*\d{1,4}[-/.]\d{1,2}[-/.]\d{1,4})?"
    r"\s*\]"
)
_CHAT_LINE_PREFIX_RE = re.compile(
    rf"^\s*(?:"
    rf"{_BRACKET_TIMESTAMP}\s*(?:[^:\n]{{1,80}}:\s*)?"
    rf"|[A-Za-z][A-Za-z0-9 _.-]{{0,24}}:\s+"
    rf"|[-*•]+\s+"
    rf")"
)
_MULTILINGUAL_GREETING_TOKEN = (
    r"(?:hi|hii+|hello|hey|bro|bhai|dude|boss|sir|madam|team|guys|all|friends|everyone|"
    r"(?:good\s+)?(?:morning|afternoon|evening|night)(?:\s+(?:team|all|everyone|folks))?|"
    r"gm|ga|ge|namaste|namaskaram|vanakkam|"
    r"salaam|adaab|sat\s+sri\s+akal|welcome|thanks|thank\s+you|ok|okay|hmm+|"
    r"sounds\s+good|got\s+it|makes\s+sense|agreed|noted|"
    r"(?:fair|good|great)\s+point(?:\s+[A-Za-z]+)?|"
    r"(?:good|nice|great)\s+catch(?:\s+[A-Za-z]+)?)"
)
_GREETING_ONLY_RE = re.compile(
    rf"^{_MULTILINGUAL_GREETING_TOKEN}(?:[,!.\-–—\s]+{_MULTILINGUAL_GREETING_TOKEN})*[,!.\-–—\s]*$",
    re.IGNORECASE,
)

_UNCERTAIN_MODIFIER_RE = re.compile(
    r"\b(?:shayad|maybe|possibly|probably|pata\s+nahi|lagta\s+nahi|emo|edo\s+oka|edo\s+okati|teliyadu|theriyala|gotthilla|ariyilla|hoyto|kuch\s+bhi)\b",
    re.IGNORECASE,
)

_ENGLISH_ACTION_HINT_RE = re.compile(
    r"\b(?:login|sign\s*up|register|payment|pay|gateway|checkout|order|menu|booking|book|profile|"
    r"dashboard|admin|search|filter|notification|notifications|email|sms|whatsapp|upload|download|"
    r"report|export|import|migrate|inventory|stock|delivery|coupon|discount|upi|card|cod|"
    r"otp|android|ios|mobile|phone|responsive|types|website|app|portal|page|feature|facility|option|"
    r"cart|chat|support|history|analytics|user|account|attendance|marks|timetable|schedule|"
    r"student|students|college|details)\b",
    re.IGNORECASE,
)

# Build compiled phrase matchers from all 22 scheduled languages
def _compile_phrase_re(phrases: tuple[str, ...]) -> re.Pattern[str] | None:
    if not phrases:
        return None
    ordered = sorted(set(phrases), key=len, reverse=True)
    parts: list[str] = []
    for p in ordered:
        escaped = re.escape(p)
        if re.fullmatch(r"[A-Za-z0-9 ]+", p):
            parts.append(rf"\b{escaped}\b")
        else:
            parts.append(escaped)
    return re.compile("|".join(parts), re.IGNORECASE)


_ALL_DEFER_PHRASES = tuple(
    p for spec in SCHEDULED_INDIAN_LANGUAGES for p in spec.defer_phrases
) + ("not now", "not required now", "not needed now", "phase 2", "in next phase", "in the next phase", "next phase")
_ALL_NEGATE_PHRASES = tuple(
    p for spec in SCHEDULED_INDIAN_LANGUAGES for p in spec.negate_phrases
)
_ALL_REQUIRE_PHRASES = tuple(
    p for spec in SCHEDULED_INDIAN_LANGUAGES for p in spec.require_phrases
)
_ALL_VIEW_PHRASES = tuple(
    p for spec in SCHEDULED_INDIAN_LANGUAGES for p in spec.view_phrases
)
_ALL_SEND_PHRASES = tuple(
    p for spec in SCHEDULED_INDIAN_LANGUAGES for p in spec.send_phrases
)
_ALL_LOCATIVES = tuple(
    p for spec in SCHEDULED_INDIAN_LANGUAGES for p in spec.locative_markers
)

_DEFER_RE = _compile_phrase_re(_ALL_DEFER_PHRASES)
_NEGATION_REGIONAL_RE = _compile_phrase_re(_ALL_NEGATE_PHRASES)
_REQUIRE_RE = _compile_phrase_re(_ALL_REQUIRE_PHRASES)
_VIEW_RE = _compile_phrase_re(_ALL_VIEW_PHRASES)
_SEND_RE = _compile_phrase_re(_ALL_SEND_PHRASES)
_LOCATIVE_RE = _compile_phrase_re(_ALL_LOCATIVES)
_ALL_ROMAN_MARKERS_RE = _compile_phrase_re(
    tuple(m for spec in SCHEDULED_INDIAN_LANGUAGES for m in spec.roman_markers)
)
_UNCERTAIN_MODIFIER_RE = _compile_phrase_re(
    tuple(p for spec in SCHEDULED_INDIAN_LANGUAGES for p in spec.uncertain_markers)
    + (
        "maybe",
        "possibly",
        "probably",
        "theriyala",
        "gotthilla",
        "ariyilla",
        "hoyto",
    )
)


class TranslatorBackend(Protocol):
    """Optional offline translation hook for future local neural models (e.g. IndicTrans2)."""

    def translate_to_english(self, text: str, source_lang: str) -> str | None:
        ...


def has_regional_negation(text: str, detected_codes: list[str] | None = None) -> bool:
    """Return True if text contains a recognized negation cue for the detected language(s)."""
    if detected_codes:
        scoped_phrases = tuple(
            p
            for code in detected_codes
            if code in LANGUAGE_BY_CODE
            for p in LANGUAGE_BY_CODE[code].negate_phrases
        )
        scoped_re = _compile_phrase_re(scoped_phrases)
        return bool(scoped_re and scoped_re.search(text))
    return bool(_NEGATION_REGIONAL_RE and _NEGATION_REGIONAL_RE.search(text))


def _score_language_match(text: str, spec: LanguageSpec) -> int:
    score = 0
    if spec.script_pattern and spec.script_pattern.search(text):
        score += 3
        for marker in spec.native_markers:
            if marker in text:
                score += 2
    for marker in spec.roman_markers:
        if re.search(rf"\b{re.escape(marker)}\b", text, re.IGNORECASE):
            score += 2
    return score


def detect_language_profile(text: str) -> dict[str, Any]:
    """Identify English, any of the 22 scheduled Indian languages, or code-mixed text."""
    scored: list[tuple[int, LanguageSpec]] = []
    for spec in SCHEDULED_INDIAN_LANGUAGES:
        sc = _score_language_match(text, spec)
        if sc > 0:
            scored.append((sc, spec))

    scored.sort(key=lambda item: item[0], reverse=True)

    # Identify meaningful English words beyond romanized regional markers
    ascii_words = re.findall(r"\b[a-zA-Z]{2,}\b", text)
    non_marker_ascii = [
        w
        for w in ascii_words
        if not (_ALL_ROMAN_MARKERS_RE and _ALL_ROMAN_MARKERS_RE.fullmatch(w))
    ]
    has_english = len(non_marker_ascii) > 0

    if not scored:
        return {
            "language": "en",
            "language_name": "English",
            "detected_codes": ["en"],
            "is_translated": False,
            "has_english": has_english,
            "has_telugu": False,
            "has_hindi": False,
        }

    top_score, top_spec = scored[0]
    distinct_langs = [spec for sc, spec in scored if sc >= max(2, top_score - 1)]
    distinct_families = {spec.script_family for spec in distinct_langs}

    if len(distinct_families) > 1:
        lang_code = "mixed"
        lang_name = "Mixed (" + ", ".join(dict.fromkeys(s.name for s in distinct_langs[:3])) + ")"
    elif has_english:
        lang_code = f"{top_spec.code}-en"
        lang_name = f"{top_spec.name} + English"
    else:
        lang_code = top_spec.code
        lang_name = top_spec.name

    detected_codes = list(dict.fromkeys(s.code for s in distinct_langs))
    return {
        "language": lang_code,
        "language_name": lang_name,
        "detected_codes": detected_codes,
        "is_translated": True,
        "has_english": has_english,
        "has_telugu": "te" in detected_codes,
        "has_hindi": "hi" in detected_codes,
    }


def _strip_chat_prefix(line: str) -> tuple[str | None, str]:
    """Remove optional chat speaker/timestamp prefix while preserving content."""
    match = _CHAT_LINE_PREFIX_RE.match(line)
    if match:
        prefix = match.group(0).strip().rstrip(":").strip()
        content = line[match.end():].strip()
        return (prefix or None), content
    return None, line.strip()


def _is_greeting_or_emoji_only(text: str) -> bool:
    stripped = (text or "").strip()
    if not stripped:
        return True
    if not any(unicodedata.category(ch)[0] in ("L", "N") for ch in stripped):
        return True
    letters_only = "".join(
        ch for ch in stripped if unicodedata.category(ch)[0] in ("L", "N", "Z") or ch in ",!.-–—"
    ).strip()
    return bool(letters_only and _GREETING_ONLY_RE.fullmatch(letters_only))


def split_chat_messages(raw_text: str) -> list[dict[str, str | None]]:
    """Split multi-message chat logs or paragraphs into individual sentence records."""
    if not raw_text or not raw_text.strip():
        return []

    records: list[dict[str, str | None]] = []
    lines = [
        ln.strip()
        for ln in raw_text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
        if ln.strip()
    ]

    for line in lines:
        speaker, body = _strip_chat_prefix(line)
        if not body or _is_greeting_or_emoji_only(body):
            continue
        parts = re.split(r"(?<=[!?।])\s+|(?<!\.\.)(?<=\.)\s+", body)
        for part in parts:
            cleaned_part = part.strip()
            if cleaned_part and not _is_greeting_or_emoji_only(cleaned_part):
                records.append({"speaker": speaker, "original_sentence": cleaned_part})

    return records


def _apply_native_glosses(text: str, detected_codes: list[str]) -> str:
    working = unicodedata.normalize("NFC", text)
    specs = [LANGUAGE_BY_CODE[c] for c in detected_codes if c in LANGUAGE_BY_CODE]
    if not specs:
        specs = list(SCHEDULED_INDIAN_LANGUAGES)
    for spec in specs:
        for src, tgt in spec.native_glossary:
            working = working.replace(unicodedata.normalize("NFC", src), f" {tgt} ")
    return re.sub(r"\s+", " ", working).strip()


def normalize_regional_sentence(
    sentence: str,
    translator: TranslatorBackend | None = None,
) -> dict[str, Any]:
    """Normalize an English, Indian-language, or code-mixed chat sentence.

    Never mutates the original sentence; returns normalized English text alongside
    language metadata, deferral flags, and uncertainty status.
    """
    original = sentence.strip()
    nfc_sentence = unicodedata.normalize("NFC", original)
    profile = detect_language_profile(nfc_sentence)
    lang = profile["language"]

    if lang == "en":
        is_deferred = bool(_DEFER_RE and _DEFER_RE.search(original))
        return {
            "original_sentence": original,
            "normalized_sentence": original,
            "language": "en",
            "language_name": "English",
            "is_translated": False,
            "is_deferred": is_deferred,
            "is_uncertain": False,
            "normalization_note": None,
        }

    working = _apply_native_glosses(nfc_sentence, profile["detected_codes"])
    has_uncertain_mod = bool(_UNCERTAIN_MODIFIER_RE and _UNCERTAIN_MODIFIER_RE.search(nfc_sentence))

    # 1. Deferred items across all 22 languages
    if _DEFER_RE and _DEFER_RE.search(nfc_sentence):
        subject = _DEFER_RE.sub("", working)
        subject = re.sub(
            r"\b(?:add|it|we|can|in|the|kuda|ippudu|cheddam|chuddam|karenge|dekhenge|pannalam|madona|cheyyam|korbo|karu|karishu|later|decide)\b",
            "",
            subject,
            flags=re.IGNORECASE,
        ).strip(" .,!?-।")
        if not subject:
            subject = "Unspecified feature"
        is_pending_decision = bool(re.search(r"\b(?:decide|decided|types?)\b", nfc_sentence, re.IGNORECASE))
        return {
            "original_sentence": original,
            "normalized_sentence": (
                f"Deferred scope (pending decision): {subject}."
                if is_pending_decision
                else f"Deferred scope (not confirmed for initial release): {subject}."
            ),
            "language": lang,
            "language_name": profile["language_name"],
            "is_translated": True,
            "is_deferred": True,
            "is_uncertain": is_pending_decision,
            "normalization_note": f"Normalized from {profile['language_name']} message; client deferred this item for later.",
        }

    # 1b. Mobile responsiveness / cross-device workability in regional-English
    if re.search(r"\bmobile\b", working, re.IGNORECASE) and re.search(
        r"\b(?:work|properly|responsive|friendly)\b", working, re.IGNORECASE
    ) and (_REQUIRE_RE and _REQUIRE_RE.search(working)):
        return {
            "original_sentence": original,
            "normalized_sentence": "The website must be mobile-responsive and work properly on mobile devices.",
            "language": lang,
            "language_name": profile["language_name"],
            "is_translated": True,
            "is_deferred": False,
            "is_uncertain": has_uncertain_mod,
            "normalization_note": f"Normalized from {profile['language_name']} mobile responsiveness requirement.",
        }

    # 2. Explicit regional negation / exclusion scoped to detected language(s)
    if has_regional_negation(original, profile["detected_codes"]):
        scoped_neg_re = _compile_phrase_re(
            tuple(
                p
                for code in profile["detected_codes"]
                if code in LANGUAGE_BY_CODE
                for p in LANGUAGE_BY_CODE[code].negate_phrases
            )
        )
        subject = scoped_neg_re.sub("", working) if scoped_neg_re else working
        subject = _UNCERTAIN_MODIFIER_RE.sub("", subject).strip(" .,!?-।") if _UNCERTAIN_MODIFIER_RE else subject.strip(" .,!?-।")
        if subject and _ENGLISH_ACTION_HINT_RE.search(subject):
            if re.search(r"\bmandatory\b", subject, re.IGNORECASE):
                cleaned_subj = re.sub(r"\bmandatory\b", "", subject, flags=re.IGNORECASE).strip(" .,!?-।")
                normalized = f"{cleaned_subj or subject} must not be mandatory."
            else:
                normalized = f"The system must not include {subject}."
            return {
                "original_sentence": original,
                "normalized_sentence": normalized,
                "language": lang,
                "language_name": profile["language_name"],
                "is_translated": True,
                "is_deferred": False,
                "is_uncertain": has_uncertain_mod,
                "normalization_note": (
                    f"Uncertain {profile['language_name']} negation; requires review."
                    if has_uncertain_mod
                    else f"Normalized from {profile['language_name']} exclusion message."
                ),
            }

    # 3. View / Display patterns
    if _VIEW_RE and _VIEW_RE.search(working):
        feature = _VIEW_RE.sub("", working).strip(" .,!?-।")
        loc_match = _LOCATIVE_RE.search(feature) if _LOCATIVE_RE else None
        if loc_match:
            container = feature[: loc_match.start()].strip(" .,!?-")
            items = feature[loc_match.end():].strip(" .,!?-")
            if container and items and _ENGLISH_ACTION_HINT_RE.search(f"{container} {items}"):
                return {
                    "original_sentence": original,
                    "normalized_sentence": f"The {container} must display {items}.",
                    "language": lang,
                    "language_name": profile["language_name"],
                    "is_translated": True,
                    "is_deferred": False,
                    "is_uncertain": has_uncertain_mod,
                    "normalization_note": f"Normalized from {profile['language_name']} display requirement.",
                }
        if feature and _ENGLISH_ACTION_HINT_RE.search(feature):
            return {
                "original_sentence": original,
                "normalized_sentence": f"Users must be able to view {feature}.",
                "language": lang,
                "language_name": profile["language_name"],
                "is_translated": True,
                "is_deferred": False,
                "is_uncertain": has_uncertain_mod,
                "normalization_note": f"Normalized from {profile['language_name']} display requirement.",
            }

    # 4. Send / Notification patterns
    if _SEND_RE and _SEND_RE.search(working):
        feature = _SEND_RE.sub("", working).strip(" .,!?-।")
        if feature and _ENGLISH_ACTION_HINT_RE.search(feature):
            return {
                "original_sentence": original,
                "normalized_sentence": f"The system must send {feature}.",
                "language": lang,
                "language_name": profile["language_name"],
                "is_translated": True,
                "is_deferred": False,
                "is_uncertain": has_uncertain_mod,
                "normalization_note": f"Normalized from {profile['language_name']} notification requirement.",
            }

    # 5. Requirement / necessity patterns (container + locative + feature + require_phrase, or feature + require_phrase)
    if _REQUIRE_RE and _REQUIRE_RE.search(working):
        body = _REQUIRE_RE.sub("", working).strip(" .,!?-।")
        body = re.sub(r"\bkuda\b", "", body, flags=re.IGNORECASE).strip(" .,!?-।")
        body = re.sub(r"\s+", " ", body).strip()
        loc_match = _LOCATIVE_RE.search(body) if _LOCATIVE_RE else None
        if loc_match:
            container = body[: loc_match.start()].strip(" .,!?-")
            feature = body[loc_match.end():].strip(" .,!?-")
            if container and feature and _ENGLISH_ACTION_HINT_RE.search(feature):
                prep_word = loc_match.group(0).strip().lower()
                if prep_word == "ki":
                    norm_text = f"{container} must have {feature}."
                else:
                    norm_text = f"The {container} must support {feature}."
                return {
                    "original_sentence": original,
                    "normalized_sentence": norm_text,
                    "language": lang,
                    "language_name": profile["language_name"],
                    "is_translated": True,
                    "is_deferred": False,
                    "is_uncertain": has_uncertain_mod,
                    "normalization_note": f"Normalized from {profile['language_name']} requirement message.",
                }
        if body and _ENGLISH_ACTION_HINT_RE.search(body):
            return {
                "original_sentence": original,
                "normalized_sentence": f"The system must support {body}.",
                "language": lang,
                "language_name": profile["language_name"],
                "is_translated": True,
                "is_deferred": False,
                "is_uncertain": has_uncertain_mod,
                "normalization_note": f"Normalized from {profile['language_name']} requirement message.",
            }

    # Optional offline neural translator hook if provided
    if translator is not None:
        translated = translator.translate_to_english(original, lang)
        if translated and translated.strip():
            return {
                "original_sentence": original,
                "normalized_sentence": translated.strip(),
                "language": lang,
                "language_name": profile["language_name"],
                "is_translated": True,
                "is_deferred": False,
                "is_uncertain": True,
                "normalization_note": f"Translated from {profile['language_name']} via offline translator; requires review.",
            }

    # Uncertain or unsupported regional phrasing: preserve original and mark for review
    return {
        "original_sentence": original,
        "normalized_sentence": working if working != original else original,
        "language": lang,
        "language_name": profile["language_name"],
        "is_translated": True,
        "is_deferred": False,
        "is_uncertain": True,
        "normalization_note": f"Detected {profile['language_name']} message with unclear phrasing; marked for review.",
    }


def normalize_regional_clauses(sentence: str) -> list[dict[str, Any]]:
    """Split a mixed-language sentence into independent clauses when safe while preserving
    the full original sentence on every returned clause record.
    """
    original = sentence.strip()
    if not original:
        return []

    # 1. Split contrast clauses like "Notifications feature kuda kavali, but notification types tarvatha decide cheddam."
    # or English "Notifications are required, but notification types will be decided later."
    but_parts = re.split(r",\s+but\s+", original, maxsplit=1, flags=re.IGNORECASE)
    if len(but_parts) == 2 and (
        (_REQUIRE_RE and _REQUIRE_RE.search(but_parts[0]))
        or re.search(r"\b(?:required|needed|must|want|need)\b", but_parts[0], re.IGNORECASE)
    ) and (
        (_DEFER_RE and _DEFER_RE.search(but_parts[1]))
        or re.search(r"\b(?:later|decided?|phase\s*2|next\s+phase)\b", but_parts[1], re.IGNORECASE)
    ):
        left = normalize_regional_sentence(but_parts[0])
        right = normalize_regional_sentence(but_parts[1])
        left["original_sentence"] = original
        right["original_sentence"] = original
        if re.search(r"\b(?:decide|decided|types?)\b", but_parts[1], re.IGNORECASE):
            right["is_deferred"] = True
            right["is_uncertain"] = True
        return [left, right]

    # 2. Split coordinated mixed clauses like "Students ki login facility undali and each student should have a separate dashboard."
    and_parts = re.split(
        r"\s+and\s+(?=(?:each|every|all|the|users?|students?|admins?|faculty|staff|customers?)\b[^.]*\b(?:should|must|can|will|need\s+to)\b)",
        original,
        maxsplit=1,
        flags=re.IGNORECASE,
    )
    if len(and_parts) == 2 and detect_language_profile(and_parts[0])["language"] != "en":
        left = normalize_regional_sentence(and_parts[0])
        right = normalize_regional_sentence(and_parts[1])
        left["original_sentence"] = original
        right["original_sentence"] = original
        right["is_translated"] = True
        right["language"] = left["language"]
        right["language_name"] = left["language_name"]
        return [left, right]

    return [normalize_regional_sentence(original)]
