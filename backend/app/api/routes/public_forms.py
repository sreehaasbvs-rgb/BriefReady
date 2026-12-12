from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.forms.link_service import get_public_form_by_token
from app.forms.response_service import submit_public_form_responses
from app.generation.question_generator import PRIORITY_RANK
from app.nlp.localization import localize_question_text, normalize_lang_code
from app.schemas.project import (
    PublicClarificationFormResponse,
    PublicFormQuestionResponse,
    PublicFormSubmissionRequest,
    PublicFormSubmissionResponse,
)

router = APIRouter(tags=["public-forms"])


@router.get(
    "/{token}",
    response_model=PublicClarificationFormResponse,
)
def access_public_form(
    token: str,
    lang: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> PublicClarificationFormResponse:
    """Publicly retrieve a clarification form using its unique shareable token."""
    try:
        form = get_public_form_by_token(db=db, token=token)
    except LookupError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except PermissionError as exc:
        raise HTTPException(
            status_code=status.HTTP_410_GONE,
            detail=str(exc),
        ) from exc

    ordered_questions = sorted(
        form.form_questions,
        key=lambda q: (PRIORITY_RANK.get(getattr(q, "priority", "Medium"), 1), q.display_order, q.id),
    )
    target_lang = normalize_lang_code(lang) if lang else None
    return PublicClarificationFormResponse(
        title=form.title,
        introduction=form.introduction,
        questions=[
            PublicFormQuestionResponse(
                question_id=q.id,
                question_text=(
                    localize_question_text(q.question_text, target_lang)
                    if target_lang
                    else q.question_text
                ),
                field_type=q.field_type,
                options=q.options,
                priority=getattr(q, "priority", "Medium"),
                display_order=idx,
            )
            for idx, q in enumerate(ordered_questions, start=1)
        ],
    )


@router.post(
    "/{token}/submit",
    response_model=PublicFormSubmissionResponse,
    status_code=status.HTTP_201_CREATED,
)
def submit_public_form(
    token: str,
    payload: PublicFormSubmissionRequest,
    db: Session = Depends(get_db),
) -> PublicFormSubmissionResponse:
    """Submit client answers to a public clarification form without authentication."""
    try:
        saved = submit_public_form_responses(
            db=db,
            token=token,
            answers=[item.model_dump() for item in payload.answers],
        )
    except LookupError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except PermissionError as exc:
        raise HTTPException(
            status_code=status.HTTP_410_GONE,
            detail=str(exc),
        ) from exc
    except FileExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        ) from exc

    return PublicFormSubmissionResponse(
        message="Your responses have been submitted successfully.",
        submitted_count=len(saved),
        submitted_at=saved[0].submitted_at,
    )
