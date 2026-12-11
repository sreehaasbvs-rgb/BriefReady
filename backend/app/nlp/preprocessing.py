import re
from typing import Any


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

    Preserves the original input, normalizes whitespace and excessive punctuation,
    and splits the cleaned text into sentences while retaining negations, modal
    verbs, and stop words.
    """
    if not description or not description.strip():
        return {
            "original_text": description,
            "cleaned_text": "",
            "sentences": [],
        }

    cleaned = _normalize_whitespace(description)
    cleaned = _normalize_punctuation(cleaned)
    sentences = _split_sentences(cleaned)

    return {
        "original_text": description,
        "cleaned_text": cleaned,
        "sentences": sentences,
    }
