from typing import Any

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session, selectinload

from app.forms.form_generator import get_project_form
from app.forms.link_service import get_public_form_by_token
from app.models.project import ClarificationForm, ClientResponse, FormQuestion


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
