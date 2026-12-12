import re
from typing import Any

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session, selectinload

from app.forms.form_generator import get_project_form
from app.forms.link_service import get_public_form_by_token
from app.models.project import ClarificationForm, ClientResponse, FormQuestion

_CONDITIONAL_OR_UNCERTAIN_CLAUSE_RE = re.compile(
    r"\b(?:"
    r"not\s+sure(?:\s+yet)?|unsure|tbd|to\s+be\s+decided|idk|don'?t\s+know|do\s+not\s+know|"
    r"maybe|perhaps|possibly|probably|depends(?:\s+on)?|only\s+if|if\s+budget\s+allows|"
    r"(?:fit|fits)\s+(?:in|inside|within)\s+(?:our|the)?\s*budget|inside\s+(?:our|the)\s+budget|"
    r"within\s+(?:our|the)\s+budget|budget\s+allows|phase\s*2|next\s+phase|decide\s+later|"
    r"later\s+phase|tarvatha|chuddam|baad\s+mein|might\s+(?:add|need|want)|could\s+be\s+added|"
    r"tentative|pending\s+confirmation"
    r")\b",
    re.IGNORECASE,
)
_DECISIVE_V1_BASELINE_RE = re.compile(
    r"\b(?:"
    r"lock\s+(?:the\s+)?fallback|ship\s+fallback\s+in\s+v1|launch\s+v1\s+with\s+a\s+manual\s+fallback|"
    r"plan\s+v1\s+around\s+primary|include\s+in\s+v1\s+once\s+dependency|"
    r"as\s+(?:the\s+)?v1\s+baseline|for\s+(?:the\s+)?v1\s+baseline|"
    r"lock\s+.{3,80}?\s+(?:for|as)\s+(?:the\s+)?v1(?:\s+baseline)?"
    r")\b",
    re.IGNORECASE,
)
_HEDGED_UNCERTAIN_MARKER_RE = re.compile(
    r"\b(?:not\s+sure(?:\s+yet)?|unsure|tbd|to\s+be\s+decided|maybe|perhaps|possibly|probably|"
    r"if\s+budget\s+allows|decide\s+later|tentative)\b",
    re.IGNORECASE,
)
_BARE_UNCLEAR_REPLY_RE = re.compile(
    r"^(?:not\s+sure(?:\s+yet)?|unsure|tbd|to\s+be\s+decided|idk|don'?t\s+know|do\s+not\s+know|"
    r"maybe|later|chuddam|probably|depends|n/a|none|unknown)\.?$",
    re.IGNORECASE,
)
_DETAILS_SUFFIX_SPLIT_RE = re.compile(r"^(.*?)\s*\(Details:\s*(.+)\)\s*$", re.IGNORECASE)
_CLAUSE_CONJUNCTION_SPLIT_RE = re.compile(
    r",\s+(?:but|however|although|yet)\s+"
    r"|,\s+and\s+(?=(?:maybe|possibly|probably|perhaps|only\s+if|if\b|we\b|they\b|it\b|whatsapp\b|sms\b|email\b|cod\b))",
    re.IGNORECASE,
)


def is_decisive_v1_baseline_choice(text: str) -> bool:
    """Return True for explicit conditional-baseline lock-in choices (e.g. 'Ship fallback in v1... Phase 2')."""
    cleaned = (text or "").strip()
    if not cleaned:
        return False
    return bool(_DECISIVE_V1_BASELINE_RE.search(cleaned)) and not bool(
        _HEDGED_UNCERTAIN_MARKER_RE.search(cleaned)
    )


def is_conditional_or_uncertain_clause(clause: str) -> bool:
    """Return True if a clause contains 'Not sure yet' or conditional/hedged markers."""
    cleaned = (clause or "").strip()
    if not cleaned:
        return True
    if is_decisive_v1_baseline_choice(cleaned):
        return False
    if _BARE_UNCLEAR_REPLY_RE.match(cleaned):
        return True
    return bool(_CONDITIONAL_OR_UNCERTAIN_CLAUSE_RE.search(cleaned))


def _split_text_into_clauses(text: str) -> list[str]:
    """Split free-text answers or multi-option replies at sentence and clause boundaries."""
    if not text or not text.strip():
        return []
    clauses: list[str] = []
    # 1. Sentence boundaries and semicolons/newlines
    primary_parts = re.split(r"(?<=[.!?])\s+|\s*;\s*|\n+", text.strip())
    for part in primary_parts:
        sub = part.strip()
        if not sub:
            continue
        # 2. Split comma-joined multiple-choice items only when an unclear option is mixed in
        comma_tokens = [tok.strip() for tok in sub.split(",") if tok.strip()]
        if len(comma_tokens) > 1 and any(
            _BARE_UNCLEAR_REPLY_RE.match(re.sub(r"^other:\s*", "", t, flags=re.IGNORECASE))
            for t in comma_tokens
        ):
            for tok in comma_tokens:
                cleaned_tok = re.sub(r"^other:\s*", "", tok, flags=re.IGNORECASE).strip()
                if cleaned_tok:
                    clauses.append(cleaned_tok)
            continue

        # 3. Contrastive or conditional conjunctions inside a sentence
        for chunk in _CLAUSE_CONJUNCTION_SPLIT_RE.split(sub):
            cleaned_chunk = re.sub(r"^other:\s*", "", chunk.strip(), flags=re.IGNORECASE).strip()
            if cleaned_chunk:
                clauses.append(cleaned_chunk)
    return clauses


def split_answer_clauses(answer: str) -> dict[str, Any]:
    """Split a normalized client answer (and Details note) into substantive vs conditional clauses."""
    raw = (answer or "").strip()
    if not raw:
        return {
            "substantive_clauses": [],
            "conditional_clauses": [],
            "substantive_main": [],
            "substantive_details": [],
            "substantive_answer": "",
            "has_substantive": False,
            "has_conditional": False,
        }

    details_match = _DETAILS_SUFFIX_SPLIT_RE.match(raw)
    if details_match:
        main_raw = details_match.group(1).strip()
        details_raw = details_match.group(2).strip()
    else:
        main_raw = raw
        details_raw = ""

    main_clauses = _split_text_into_clauses(main_raw)
    details_clauses = _split_text_into_clauses(details_raw)

    substantive_main: list[str] = []
    substantive_details: list[str] = []
    conditional_clauses: list[str] = []

    for c in main_clauses:
        if is_conditional_or_uncertain_clause(c):
            conditional_clauses.append(c)
        else:
            substantive_main.append(c)

    for c in details_clauses:
        if is_conditional_or_uncertain_clause(c):
            conditional_clauses.append(c)
        else:
            substantive_details.append(c)

    substantive_clauses = substantive_main + substantive_details

    def _join_clauses(items: list[str]) -> str:
        if not items:
            return ""
        if len(items) == 1:
            return items[0]
        if any(i.endswith((".", "!", "?")) for i in items[:-1]):
            return " ".join(items)
        return ", ".join(items)

    main_joined = _join_clauses(substantive_main)
    details_joined = _join_clauses(substantive_details)
    if main_joined and details_joined:
        substantive_answer = f"{main_joined} (Details: {details_joined})"
    elif main_joined:
        substantive_answer = main_joined
    elif details_joined:
        substantive_answer = details_joined
    else:
        substantive_answer = ""

    return {
        "substantive_clauses": substantive_clauses,
        "conditional_clauses": conditional_clauses,
        "substantive_main": substantive_main,
        "substantive_details": substantive_details,
        "substantive_answer": substantive_answer,
        "has_substantive": bool(substantive_clauses),
        "has_conditional": bool(conditional_clauses),
    }


def _normalize_answer(
    field_type: str,
    raw_answer: Any,
    options: list[str] | None = None,
    other_text: str | None = None,
    additional_details: str | None = None,
) -> str:
    """Validate and normalize a client answer according to field type and options."""
    details_suffix = (
        f" (Details: {additional_details.strip()})"
        if isinstance(additional_details, str) and additional_details.strip()
        else ""
    )

    if field_type == "Yes/No":
        if isinstance(raw_answer, bool):
            return ("Yes" if raw_answer else "No") + details_suffix
        if isinstance(raw_answer, str):
            cleaned = raw_answer.strip().lower()
            if cleaned in {"yes", "true"}:
                return "Yes" + details_suffix
            if cleaned in {"no", "false"}:
                return "No" + details_suffix
        raise ValueError("Answer for a Yes/No question must be 'Yes', 'No', or a boolean.")

    if field_type == "Single choice":
        if not isinstance(raw_answer, str) or not raw_answer.strip():
            raise ValueError("Please select an option for this Single choice question.")
        chosen = raw_answer.strip()
        if options and chosen not in options:
            if (
                len(chosen.split()) >= 3
                and any(opt.lower() == "other" for opt in options)
            ):
                return f"Other: {chosen}{details_suffix}"
            raise ValueError(f"Selected option '{chosen}' is not a valid choice.")
        if chosen.lower() == "other":
            if not isinstance(other_text, str) or not other_text.strip():
                raise ValueError("Please specify details when selecting 'Other'.")
            return f"Other: {other_text.strip()}{details_suffix}"
        return f"{chosen}{details_suffix}"

    if field_type == "Multiple choice":
        if isinstance(raw_answer, list):
            items = [
                str(item).strip()
                for item in raw_answer
                if isinstance(item, str) and item.strip()
            ]
        elif isinstance(raw_answer, str) and raw_answer.strip():
            items = [part.strip() for part in raw_answer.split(",") if part.strip()]
        else:
            raise ValueError("Answer for a Multiple choice question must not be empty.")

        if not items:
            raise ValueError("Answer for a Multiple choice question must not be empty.")

        if options:
            invalid = [item for item in items if item not in options]
            if invalid:
                if (
                    isinstance(raw_answer, str)
                    and len(invalid) == len(items)
                    and len(raw_answer.strip().split()) >= 3
                    and any(opt.lower() == "other" for opt in options)
                ):
                    return f"Other: {raw_answer.strip()}{details_suffix}"
                raise ValueError(f"Invalid choice(s) selected: {', '.join(invalid)}.")

        if any(item.lower() == "other" for item in items):
            if not isinstance(other_text, str) or not other_text.strip():
                raise ValueError("Please specify details when selecting 'Other'.")
            items = [
                f"Other: {other_text.strip()}" if item.lower() == "other" else item
                for item in items
            ]

        return f"{', '.join(items)}{details_suffix}"

    if isinstance(raw_answer, str):
        cleaned = raw_answer.strip()
        if not cleaned:
            raise ValueError("Answer must not be empty or whitespace-only.")
        return f"{cleaned}{details_suffix}"

    raise ValueError(f"Invalid answer type for '{field_type}' question; expected text.")


def submit_public_form_responses(
    db: Session,
    token: str,
    answers: list[dict[str, Any]],
) -> list[ClientResponse]:
    """Validate and persist client answers for an active, non-expired public form."""
    form = get_public_form_by_token(db, token)

    existing_submission = db.scalars(
        select(ClientResponse.id).where(ClientResponse.form_id == form.id)
    ).first()
    if existing_submission is not None:
        raise FileExistsError(
            "Responses have already been submitted for this clarification form."
        )

    if not answers:
        raise ValueError("At least one answer must be provided.")

    form_questions: dict[int, FormQuestion] = {
        q.id: q for q in form.form_questions
    }
    if not form_questions:
        raise ValueError("This clarification form has no questions to answer.")

    submitted_by_qid: dict[int, str] = {}
    for item in answers:
        qid = item.get("question_id")
        if not isinstance(qid, int) or qid not in form_questions:
            raise ValueError(
                f"Question ID {qid} does not belong to this clarification form."
            )
        if qid in submitted_by_qid:
            raise ValueError(
                f"Duplicate answer provided for question ID {qid}."
            )

        question = form_questions[qid]
        submitted_by_qid[qid] = _normalize_answer(
            question.field_type,
            item.get("answer"),
            options=question.options,
            other_text=item.get("other_text"),
            additional_details=item.get("additional_details"),
        )

    missing_qids = [qid for qid in form_questions if qid not in submitted_by_qid]
    if missing_qids:
        raise ValueError(
            f"All required form questions must be answered. Missing question ID(s): {missing_qids}."
        )

    created_responses: list[ClientResponse] = []
    try:
        for qid, normalized_answer in submitted_by_qid.items():
            record = ClientResponse(
                form_id=form.id,
                question_id=qid,
                answer=normalized_answer,
            )
            db.add(record)
            created_responses.append(record)

        db.commit()
        for record in created_responses:
            db.refresh(record)
    except IntegrityError as exc:
        db.rollback()
        raise FileExistsError(
            "Responses have already been submitted for this clarification form."
        ) from exc
    except SQLAlchemyError as exc:
        db.rollback()
        raise RuntimeError("Failed to save client responses.") from exc

    return created_responses


def get_project_form_responses(
    db: Session,
    project_id: int,
) -> tuple[ClarificationForm, list[ClientResponse]]:
    """Retrieve all client responses for a project's active clarification form."""
    form = get_project_form(db, project_id)
    if form is None:
        raise LookupError(
            f"No active clarification form found for project {project_id}."
        )

    stmt = (
        select(ClientResponse)
        .where(ClientResponse.form_id == form.id)
        .options(selectinload(ClientResponse.question))
        .order_by(ClientResponse.id.asc())
    )
    responses = list(db.scalars(stmt).all())
    return form, responses
