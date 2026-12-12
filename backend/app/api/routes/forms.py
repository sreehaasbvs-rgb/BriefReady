from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import get_current_user, verify_project_ownership

from app.database.session import get_db
from app.forms.form_generator import generate_clarification_form, get_project_form
from app.generation.question_generator import PRIORITY_RANK
from app.forms.link_service import (
    deactivate_shareable_link,
    generate_shareable_link,
    get_shareable_link,
)
from app.forms.response_service import get_project_form_responses
from app.models.project import ClarificationForm, User
from app.schemas.project import (
    ClarificationFormResponse,
    ClientResponseItemResponse,
    FormGenerateRequest,
    FormQuestionResponse,
    ProjectResponsesSummaryResponse,
    ShareableLinkRequest,
    ShareableLinkResponse,
)

router = APIRouter(tags=["forms"], dependencies=[Depends(get_current_user)])


def _to_form_response(form: ClarificationForm) -> ClarificationFormResponse:
    ordered_questions = sorted(
        form.form_questions,
        key=lambda q: (PRIORITY_RANK.get(getattr(q, "priority", "Medium"), 1), q.display_order, q.id),
    )
    return ClarificationFormResponse(
        form_id=form.id,
        project_id=form.project_id,
        project_description=form.project.original_description,
        title=form.title,
        introduction=form.introduction,
        status=form.status,
        created_at=form.created_at,
        questions=[
            FormQuestionResponse(
                id=q.id,
                clarification_question_id=q.clarification_question_id,
                question_text=q.question_text,
                field_type=q.field_type,
                options=q.options,
                priority=getattr(q, "priority", "Medium"),
                display_order=idx,
            )
            for idx, q in enumerate(ordered_questions, start=1)
        ],
    )


@router.post(
    "/{project_id}/form",
    response_model=ClarificationFormResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_project_form(
    project_id: int,
    payload: FormGenerateRequest | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ClarificationFormResponse:
    """Generate a client clarification form from approved project questions."""
    verify_project_ownership(db, project_id, current_user)
    try:
        form = generate_clarification_form(
            db=db,
            project_id=project_id,
            title=payload.title if payload else None,
            introduction=payload.introduction if payload else None,
        )
    except LookupError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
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

    return _to_form_response(form)


def _to_link_response(form: ClarificationForm, public_url: str) -> ShareableLinkResponse:
    return ShareableLinkResponse(
        form_id=form.id,
        project_id=form.project_id,
        public_token=form.public_token or "",
        public_url=public_url,
        is_link_active=form.is_link_active,
        link_created_at=form.link_created_at or form.created_at,
        link_expires_at=form.link_expires_at,
    )


@router.post(
    "/{project_id}/form/link",
    response_model=ShareableLinkResponse,
)
def create_or_get_form_link(
    project_id: int,
    payload: ShareableLinkRequest | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ShareableLinkResponse:
    """Generate or retrieve an active shareable public link for a project's form."""
    verify_project_ownership(db, project_id, current_user)
    try:
        form, public_url = generate_shareable_link(
            db=db,
            project_id=project_id,
            expires_in_days=payload.expires_in_days if payload else None,
        )
    except LookupError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        ) from exc

    return _to_link_response(form, public_url)


@router.get(
    "/{project_id}/form/link",
    response_model=ShareableLinkResponse,
)
def retrieve_form_link(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ShareableLinkResponse:
    """Retrieve an existing active shareable link without generating a new token."""
    verify_project_ownership(db, project_id, current_user)
    try:
        form, public_url = get_shareable_link(db=db, project_id=project_id)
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

    return _to_link_response(form, public_url)


@router.patch(
    "/{project_id}/form/link/deactivate",
    response_model=dict[str, str],
)
def deactivate_form_link(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Deactivate the shareable public link for a project's form."""
    verify_project_ownership(db, project_id, current_user)
    try:
        deactivate_shareable_link(db=db, project_id=project_id)
    except LookupError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    return {"message": "Shareable form link deactivated successfully"}


@router.get(
    "/{project_id}/form/responses",
    response_model=ProjectResponsesSummaryResponse,
)
def retrieve_project_form_responses(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProjectResponsesSummaryResponse:
    """Retrieve client responses submitted for a project's clarification form."""
    verify_project_ownership(db, project_id, current_user)
    try:
        form, responses = get_project_form_responses(db=db, project_id=project_id)
    except LookupError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    return ProjectResponsesSummaryResponse(
        project_id=form.project_id,
        form_id=form.id,
        form_title=form.title,
        total_responses=len(responses),
        responses=[
            ClientResponseItemResponse(
                id=resp.id,
                form_id=resp.form_id,
                question_id=resp.question_id,
                question_text=resp.question.question_text,
                field_type=resp.question.field_type,
                answer=resp.answer,
                submitted_at=resp.submitted_at,
            )
            for resp in responses
        ],
    )


@router.get(
    "/{project_id}/form",
    response_model=ClarificationFormResponse,
)
def retrieve_project_form(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ClarificationFormResponse:
    """Retrieve the active client clarification form for a project."""
    verify_project_ownership(db, project_id, current_user)
    try:
        form = get_project_form(db=db, project_id=project_id)
    except LookupError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    if form is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No active clarification form found for project {project_id}.",
        )

    return _to_form_response(form)


def _to_link_response(form: ClarificationForm, public_url: str) -> ShareableLinkResponse:
    return ShareableLinkResponse(
        form_id=form.id,
        project_id=form.project_id,
        public_token=form.public_token or "",
        public_url=public_url,
        is_link_active=form.is_link_active,
        link_created_at=form.link_created_at or form.created_at,
        link_expires_at=form.link_expires_at,
    )


@router.post(
    "/{project_id}/form/link",
    response_model=ShareableLinkResponse,
)
def create_or_get_form_link(
    project_id: int,
    payload: ShareableLinkRequest | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ShareableLinkResponse:
    """Generate or retrieve an active shareable public link for a project's form."""
    verify_project_ownership(db, project_id, current_user)
    try:
        form, public_url = generate_shareable_link(
            db=db,
            project_id=project_id,
            expires_in_days=payload.expires_in_days if payload else None,
        )
    except LookupError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        ) from exc

    return _to_link_response(form, public_url)


@router.get(
    "/{project_id}/form/link",
    response_model=ShareableLinkResponse,
)
def retrieve_form_link(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ShareableLinkResponse:
    """Retrieve an existing active shareable link without generating a new token."""
    verify_project_ownership(db, project_id, current_user)
    try:
        form, public_url = get_shareable_link(db=db, project_id=project_id)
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

    return _to_link_response(form, public_url)


@router.patch(
    "/{project_id}/form/link/deactivate",
    response_model=dict[str, str],
)
def deactivate_form_link(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Deactivate the shareable public link for a project's form."""
    verify_project_ownership(db, project_id, current_user)
    try:
        deactivate_shareable_link(db=db, project_id=project_id)
    except LookupError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    return {"message": "Shareable form link deactivated successfully"}


@router.get(
    "/{project_id}/form/responses",
    response_model=ProjectResponsesSummaryResponse,
)
def retrieve_project_form_responses(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProjectResponsesSummaryResponse:
    """Retrieve client responses submitted for a project's clarification form."""
    verify_project_ownership(db, project_id, current_user)
    try:
        form, responses = get_project_form_responses(db=db, project_id=project_id)
    except LookupError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    return ProjectResponsesSummaryResponse(
        project_id=form.project_id,
        form_id=form.id,
        form_title=form.title,
        total_responses=len(responses),
        responses=[
            ClientResponseItemResponse(
                id=resp.id,
                form_id=resp.form_id,
                question_id=resp.question_id,
                question_text=resp.question.question_text,
                field_type=resp.question.field_type,
                answer=resp.answer,
                submitted_at=resp.submitted_at,
            )
            for resp in responses
        ],
    )
