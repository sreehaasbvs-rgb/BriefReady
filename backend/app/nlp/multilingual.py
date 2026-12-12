import re
import unicodedata
from typing import Any, Protocol

from app.nlp.indian_languages import LANGUAGE_BY_CODE, SCHEDULED_INDIAN_LANGUAGES, LanguageSpec

# Chat line prefixes like "[10:24] Client:", "Ramesh - ", "- "
_CHAT_LINE_PREFIX_RE = re.compile(
    r"^\s*(?:\[\d{1,2}:\d{2}(?:\s*[AP]M)?\]\s*)?(?:[A-Za-z][A-Za-z0-9 _.-]{0,24}:\s+|[-*•]+\s+)"
)

_ENGLISH_ACTION_HINT_RE = re.compile(
    r"\b(?:login|sign\s*up|register|payment|pay|checkout|order|menu|booking|book|profile|"
    r"dashboard|admin|search|filter|notification|email|sms|whatsapp|upload|download|"
    r"report|export|website|app|portal|page|feature|option|cart|chat|support|history|analytics|user|account)\b",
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
) + ("not now", "phase 2", "in next phase")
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
        if not body:
            continue
        parts = re.split(r"(?<=[!?।])\s+|(?<!\.\.)(?<=\.)\s+", body)
        for part in parts:
            cleaned_part = part.strip()
            if cleaned_part:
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
    if _DEFER_RE and _DEFER_RE.search(original):
        subject = _DEFER_RE.sub("", working)
        subject = re.sub(
            r"\b(?:add|cheddam|chuddam|karenge|dekhenge|pannalam|madona|cheyyam|korbo|karu|karishu|later)\b",
            "",
            subject,
            flags=re.IGNORECASE,
        ).strip(" .,!?-।")
        if not subject:
            subject = "Unspecified feature"
        return {
            "original_sentence": original,
            "normalized_sentence": f"Deferred scope (not confirmed for initial release): {subject}.",
            "language": lang,
            "language_name": profile["language_name"],
            "is_translated": True,
            "is_deferred": True,
            "is_uncertain": False,
            "normalization_note": f"Normalized from {profile['language_name']} message; client deferred this item for later.",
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
        loc_match = _LOCATIVE_RE.search(body) if _LOCATIVE_RE else None
        if loc_match:
            container = body[: loc_match.start()].strip(" .,!?-")
            feature = body[loc_match.end():].strip(" .,!?-")
            if container and feature and _ENGLISH_ACTION_HINT_RE.search(f"{container} {feature}"):
                return {
                    "original_sentence": original,
                    "normalized_sentence": f"The {container} must support {feature}.",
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
