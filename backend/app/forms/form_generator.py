import json
import re

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, selectinload

from app.database.repository import get_project_by_id, get_project_questions
from app.generation.question_generator import PRIORITY_RANK
from app.models.project import ClarificationForm, FormQuestion

ALLOWED_FIELD_TYPES: tuple[str, ...] = (
    "Short text",
    "Long text",
    "Single choice",
    "Multiple choice",
    "Yes/No",
)

_YES_NO_START = re.compile(
    r"^(?:do|does|did|is|are|will|would|should|can|could|have|has)\b",
    re.IGNORECASE,
)
_OPEN_ENDED_TERMS = re.compile(
    r"\b(?:which|what|who|where|when|why|how|describe|explain|detail|details|list)\b",
    re.IGNORECASE,
)
_LONG_TEXT_TERMS = re.compile(
    r"\b(?:describe|explain|in more detail|details|workflow|expectations|requirements)\b",
    re.IGNORECASE,
)
_MULTIPLE_CHOICE_TERMS = re.compile(
    r"\b(?:select all|multiple|which\s+(?:channels|methods|gateways|features))\b",
    re.IGNORECASE,
)

DEFAULT_FORM_TITLE = "Project Clarification Form"
DEFAULT_FORM_INTRO = (
    "Thank you for sharing your project idea. Please answer the questions below "
    "so we can clarify any missing details and prepare an accurate development plan."
)


def determine_field_type(
    question_text: str,
    options: list[str] | None = None,
) -> str:
    """Assign an appropriate client-friendly answer field type without inventing options."""
    if options:
        if _MULTIPLE_CHOICE_TERMS.search(question_text):
            return "Multiple choice"
        return "Single choice"

    if _YES_NO_START.search(question_text.strip()) and not _OPEN_ENDED_TERMS.search(
        question_text
    ):
        return "Yes/No"

    if _LONG_TEXT_TERMS.search(question_text):
        return "Long text"

    return "Short text"


def generate_clarification_form(
    db: Session,
    project_id: int,
    title: str | None = None,
    introduction: str | None = None,
) -> ClarificationForm:
    """Generate and persist a clarification form from a project's approved questions."""
    project = get_project_by_id(db, project_id)
    if project is None:
        raise LookupError(f"Project with ID {project_id} was not found.")

    existing_active = db.scalars(
        select(ClarificationForm).where(
            ClarificationForm.project_id == project_id,
            ClarificationForm.status == "active",
        )
    ).first()
    if existing_active is not None:
        raise ValueError(
            f"An active clarification form already exists for project {project_id}."
        )

    approved_questions = get_project_questions(db, project_id, status="Approved")
    if not approved_questions:
        raise ValueError(
            f"Project {project_id} has no approved clarification questions."
        )

    approved_questions.sort(
        key=lambda q: (PRIORITY_RANK.get(q.priority, 1), q.id)
    )

    form_title = (title or "").strip() or DEFAULT_FORM_TITLE
    form_intro = (introduction or "").strip() or DEFAULT_FORM_INTRO

    form = ClarificationForm(
        project_id=project_id,
        title=form_title,
        introduction=form_intro,
        status="active",
    )

    try:
        db.add(form)
        db.flush()

        for index, question in enumerate(approved_questions, start=1):
            options = question.options
            if question.field_type in ALLOWED_FIELD_TYPES and (
                question.field_type not in {"Single choice", "Multiple choice"} or options
            ):
                field_type = question.field_type
            else:
                field_type = determine_field_type(question.question_text, options=options)

            form_question = FormQuestion(
                form_id=form.id,
                clarification_question_id=question.id,
                question_text=question.question_text,
                field_type=field_type,
                options_json=question.options_json,
                priority=question.priority,
                display_order=index,
            )
            db.add(form_question)

        db.commit()
    except SQLAlchemyError as exc:
        db.rollback()
        raise RuntimeError("Failed to persist clarification form.") from exc

    return get_project_form(db, project_id)  # type: ignore[return-value]


def get_project_form(db: Session, project_id: int) -> ClarificationForm | None:
    """Retrieve the active clarification form for a project, or None if not generated."""
    project = get_project_by_id(db, project_id)
    if project is None:
        raise LookupError(f"Project with ID {project_id} was not found.")

    stmt = (
        select(ClarificationForm)
        .where(
            ClarificationForm.project_id == project_id,
            ClarificationForm.status == "active",
        )
        .options(
            selectinload(ClarificationForm.form_questions),
            selectinload(ClarificationForm.project),
        )
    )
    return db.scalars(stmt).first()
