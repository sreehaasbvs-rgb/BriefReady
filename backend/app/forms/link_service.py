import os
import secrets
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session, selectinload

from app.forms.form_generator import get_project_form
from app.models.project import ClarificationForm

DEFAULT_BASE_URL = "http://127.0.0.1:8000"


def get_base_url() -> str:
    """Return the configured public base URL without a trailing slash."""
    return os.getenv("BASE_URL", DEFAULT_BASE_URL).strip().rstrip("/")


def build_public_url(token: str) -> str:
    """Construct the public URL for accessing a clarification form by token."""
    return f"{get_base_url()}/api/v1/public/forms/{token}"


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _is_expired(expires_at: datetime | None) -> bool:
    """Check whether an optional expiration timestamp has passed."""
    if expires_at is None:
        return False
    aware_expiry = (
        expires_at.replace(tzinfo=timezone.utc)
        if expires_at.tzinfo is None
        else expires_at
    )
    return _utc_now() >= aware_expiry


def _generate_unique_token(db: Session, max_attempts: int = 5) -> str:
    """Generate a cryptographically secure token guaranteed unique in the database."""
    for _ in range(max_attempts):
        candidate = secrets.token_urlsafe(32)
        existing = db.scalars(
            select(ClarificationForm.id).where(
                ClarificationForm.public_token == candidate
            )
        ).first()
        if existing is None:
            return candidate
    raise RuntimeError("Unable to generate a unique shareable token.")


def generate_shareable_link(
    db: Session,
    project_id: int,
    expires_in_days: int | None = None,
) -> tuple[ClarificationForm, str]:
    """Generate or reuse an active shareable link for a project's clarification form."""
    form = get_project_form(db, project_id)
    if form is None:
        raise LookupError(
            f"No active clarification form found for project {project_id}."
        )

    if (
        form.public_token
        and form.is_link_active
        and not _is_expired(form.link_expires_at)
    ):
        return form, build_public_url(form.public_token)

    now = _utc_now()
    expires_at = (
        now + timedelta(days=expires_in_days) if expires_in_days is not None else None
    )

    for _ in range(5):
        token = _generate_unique_token(db)
        form.public_token = token
        form.link_created_at = now
        form.link_expires_at = expires_at
        form.is_link_active = True
        try:
            db.commit()
            db.refresh(form)
            return form, build_public_url(token)
        except IntegrityError:
            db.rollback()
            continue
        except SQLAlchemyError as exc:
            db.rollback()
            raise RuntimeError("Failed to persist shareable link.") from exc

    raise RuntimeError("Token collision persisted after multiple attempts.")


def get_shareable_link(db: Session, project_id: int) -> tuple[ClarificationForm, str]:
    """Retrieve an existing active shareable link without creating a new token."""
    form = get_project_form(db, project_id)
    if form is None or not form.public_token:
        raise LookupError(
            f"No shareable link found for project {project_id}."
        )
    if not form.is_link_active:
        raise PermissionError("The shareable link for this form is deactivated.")
    if _is_expired(form.link_expires_at):
        raise PermissionError("The shareable link for this form has expired.")
    return form, build_public_url(form.public_token)


def deactivate_shareable_link(db: Session, project_id: int) -> ClarificationForm:
    """Deactivate an existing shareable link for a project's clarification form."""
    form = get_project_form(db, project_id)
    if form is None or not form.public_token:
        raise LookupError(f"No shareable link found for project {project_id}.")

    form.is_link_active = False
    db.commit()
    db.refresh(form)
    return form


def get_public_form_by_token(db: Session, token: str) -> ClarificationForm:
    """Resolve a public token to an active, non-expired clarification form."""
    cleaned_token = token.strip()
    if not cleaned_token:
        raise LookupError("Clarification form link not found.")

    stmt = (
        select(ClarificationForm)
        .where(ClarificationForm.public_token == cleaned_token)
        .options(selectinload(ClarificationForm.form_questions))
    )
    form = db.scalars(stmt).first()
    if form is None:
        raise LookupError("Clarification form link not found.")

    if form.status != "active" or not form.is_link_active:
        raise PermissionError("This clarification form link has been deactivated.")

    if _is_expired(form.link_expires_at):
        raise PermissionError("This clarification form link has expired.")

    return form
