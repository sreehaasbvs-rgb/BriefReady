import re
import unicodedata
from typing import Any

from app.nlp.multilingual import normalize_regional_clauses, split_chat_messages

_BRACKET_TIMESTAMP = (
    r"\[\s*"
    r"(?:\d{1,4}[-/.]\d{1,2}[-/.]\d{1,4},?\s*)?"
    r"\d{1,2}:\d{2}(?::\d{2})?\s*(?:AM|PM|am|pm)?"
    r"(?:\s*,\s*\d{1,4}[-/.]\d{1,2}[-/.]\d{1,4})?"
    r"\s*\]"
)
_WHATSAPP_CHAT_PREFIX_RE = re.compile(
    rf"^{_BRACKET_TIMESTAMP}\s*[^:\n]{{1,80}}:\s*"
)
_TIMESTAMP_ONLY_PREFIX_RE = re.compile(
    rf"^{_BRACKET_TIMESTAMP}\s*"
)
_GREETING_TOKEN = (
    r"(?:hi|hii+|hello|hey|bro|bhai|dude|boss|sir|madam|team|guys|all|friends|everyone|"
    r"(?:good\s+)?(?:morning|afternoon|evening|night)(?:\s+(?:team|all|everyone|folks))?|"
    r"gm|ga|ge|namaste|namaskaram|vanakkam|"
    r"salaam|adaab|sat\s+sri\s+akal|welcome|thanks|thank\s+you|ok|okay|hmm+|"
    r"sounds\s+good|got\s+it|makes\s+sense|agreed|noted|understood|sure|right|"
    r"(?:fair|good|great)\s+point(?:\s+[A-Za-z]+)?|"
    r"(?:good|nice|great)\s+catch(?:\s+[A-Za-z]+)?|"
    r"let'?s\s+get\s+(?:this\s+moving|started)(?:\s+asap)?|thanks(?:\s+(?:team|all|everyone|[A-Za-z]+))?)"
)
_CONVERSATIONAL_GREETING_ONLY_RE = re.compile(
    rf"^{_GREETING_TOKEN}(?:[,!.\-–—\s]+{_GREETING_TOKEN})*[,!.\-–—\s]*$",
    re.IGNORECASE,
)
_LEADING_GREETING_CLAUSE_RE = re.compile(
    r"^(?:(?:hi|hii+|hello|hey|bro|bhai|team|(?:good\s+)?(?:morning|afternoon|evening|night)(?:\s+(?:team|all|everyone|folks))?|"
    r"(?:fair|good|great)\s+point(?:\s+[A-Za-z]+)?|(?:good|nice|great)\s+catch(?:\s+[A-Za-z]+)?|"
    r"makes\s+sense|sounds\s+good|agreed|got\s+it|noted|"
    r"namaste|namaskaram|vanakkam)\b[\s,!.\-–—]*)+(?=[A-Za-z0-9\u0900-\u0D7F])",
    re.IGNORECASE,
)
_TITLE_OPENER_RE = re.compile(
    r"^(?:sharing\s+(?:[a-z]+\s+){0,2}(?:notes|minutes|updates?|summary|recap)\s+from\s+(?:our|the|a)\s+[^.!?\n]{1,60}?\bfor\s+(?:the\s+)?|"
    r"here\s+(?:are|is)\s+(?:[a-z]+\s+){0,2}(?:notes|minutes|recap)\s+(?:from|for)\s+[^.!?\n]{1,60}?[:,—–-]\s*|"
    r"following\s+up\s+on\s+[^.!?\n]{1,60}?[:,—–-]\s*)",
    re.IGNORECASE,
)


def _has_alnum_chars(text: str) -> bool:
    return any(unicodedata.category(ch)[0] in ("L", "N") for ch in text)


def is_conversational_greeting(text: str) -> bool:
    """Return True for standalone greetings, acknowledgements, or emoji/symbol-only lines."""
    stripped = (text or "").strip()
    if not stripped or not _has_alnum_chars(stripped):
        return True
    alnum_and_punct = "".join(
        ch
        for ch in stripped
        if unicodedata.category(ch)[0] in ("L", "N", "Z") or ch in ",!.-–—"
    ).strip()
    return bool(
        alnum_and_punct and _CONVERSATIONAL_GREETING_ONLY_RE.fullmatch(alnum_and_punct)
    )


def strip_chat_headers_and_greetings(text: str) -> str:
    """Strip chat timestamps, sender prefixes, and conversational greetings line by line."""
    if not text or not text.strip():
        return ""
    cleaned_lines: list[str] = []
    for raw_line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        line = _WHATSAPP_CHAT_PREFIX_RE.sub("", raw_line.strip())
        line = _TIMESTAMP_ONLY_PREFIX_RE.sub("", line).strip()
        if not line or is_conversational_greeting(line):
            continue
        # Remove leading standalone greeting clause before actual requirement (e.g. "Bro good morning, we need...")
        stripped_lead = _LEADING_GREETING_CLAUSE_RE.sub("", line).strip(" ,!-–—")
        if stripped_lead and not is_conversational_greeting(stripped_lead):
            line = stripped_lead
        if line and not is_conversational_greeting(line):
            cleaned_lines.append(line)
    return "\n".join(cleaned_lines).strip()


def derive_project_title(
    description: str,
    explicit_name: str | None = None,
    max_len: int = 60,
) -> str:
    """Derive a clean project title free of chat headers and conversational greetings."""
    cleaned_explicit = (explicit_name or "").strip()
    if cleaned_explicit:
        sanitized_explicit = strip_chat_headers_and_greetings(cleaned_explicit)
        return sanitized_explicit or cleaned_explicit

    cleaned_body = strip_chat_headers_and_greetings(description or "")
    candidate_source = cleaned_body or (description or "").strip()
    # Strip bare speaker prefix if present on first line (e.g., "Client: Build...")
    candidate_source = re.sub(r"^[A-Za-z][A-Za-z0-9 _.-]{0,24}:\s+", "", candidate_source)
    candidate_source = _TITLE_OPENER_RE.sub("", candidate_source).strip()
    single_line = " ".join(candidate_source.split())
    if not single_line:
        return "Untitled Project"
    return single_line[:max_len] + ("..." if len(single_line) > max_len else "")


def _normalize_whitespace(text: str) -> str:
    """Normalize line endings, collapse repeated spaces, and trim blank lines."""
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    normalized = re.sub(r"[ \t]+", " ", normalized)
    normalized = re.sub(r" *\n *", "\n", normalized)
    normalized = re.sub(r"\n{2,}", "\n", normalized)
    return normalized.strip()


def _normalize_punctuation(text: str) -> str:
    """Collapse excessive repeated punctuation while preserving meaning."""
    normalized = re.sub(r"([!?,;:])\1+", r"\1", text)
    normalized = re.sub(r"\.{4,}", "...", normalized)
    normalized = re.sub(r"(?<!\.)\.\.(?!\.)", ".", normalized)
    return normalized


def _split_sentences(text: str) -> list[str]:
    """Split cleaned text into non-empty sentences."""
    if not text:
        return []
    parts = re.split(r"(?<=[!?])\s+|(?<!\.\.)(?<=\.)\s+|\n+", text)
    return [part.strip() for part in parts if part.strip()]


def preprocess_description(description: str) -> dict[str, Any]:
    """Preprocess a project description without altering its requirements meaning.

    Preserves the original input, strips chat headers and greetings, normalizes
    whitespace and excessive punctuation, and splits the cleaned text into sentences
    while retaining negations, modal verbs, and stop words.
    """
    if not description or not description.strip():
        return {
            "original_text": description,
            "cleaned_text": "",
            "sentences": [],
        }

    cleaned = _normalize_whitespace(description)
    cleaned = strip_chat_headers_and_greetings(cleaned)
    cleaned = _normalize_punctuation(cleaned)
    sentences = [s for s in _split_sentences(cleaned) if not is_conversational_greeting(s)]

    chat_records = split_chat_messages(cleaned)
    sentence_records: list[dict[str, Any]] = []
    detected_languages: list[str] = []
    seen_langs: set[str] = set()

    for rec in chat_records:
        orig_sent = rec["original_sentence"] or ""
        if not orig_sent or is_conversational_greeting(orig_sent):
            continue
        for norm in normalize_regional_clauses(orig_sent):
            norm["speaker"] = rec.get("speaker")
            sentence_records.append(norm)
            lang = norm["language"]
            if lang not in seen_langs:
                seen_langs.add(lang)
                detected_languages.append(lang)

    return {
        "original_text": description,
        "cleaned_text": cleaned,
        "sentences": sentences,
        "sentence_records": sentence_records,
        "detected_languages": detected_languages,
    }
