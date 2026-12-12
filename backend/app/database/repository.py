import json
from typing import Any

from sqlalchemy import case, select
from sqlalchemy.orm import Session, selectinload

from app.generation.question_generator import normalize_question_priority
from app.nlp.preprocessing import derive_project_title

from app.models.project import (
    ClarificationForm,
    ClarificationQuestion,
    MissingInformation,
    Project,
    Requirement,
    RequirementBaseline,
)
from app.services.impact_service import compute_post_approval_impact


ALLOWED_QUESTION_STATUSES: dict[str, str] = {
    "pending": "Pending",
    "approved": "Approved",
    "rejected": "Rejected",
}


def _normalize_question_status(status: str) -> str:
    """Validate and normalize a clarification question status."""
    key = status.strip().lower()
    if key not in ALLOWED_QUESTION_STATUSES:
        raise ValueError(
            f"Invalid question status '{status}'. Must be one of: Pending, Approved, Rejected."
        )
    return ALLOWED_QUESTION_STATUSES[key]


def _require_project(db: Session, project_id: int) -> Project:
    """Fetch a project by ID or raise ValueError if it does not exist."""
    if not isinstance(project_id, int) or project_id <= 0:
        raise ValueError(f"Invalid project ID: {project_id}")
    project = db.get(Project, project_id)
    if project is None:
        raise ValueError(f"Project with ID {project_id} was not found.")
    return project


def _get_project_question(
    db: Session,
    project_id: int,
    question_id: int,
) -> ClarificationQuestion:
    """Fetch a question ensuring both the project and ownership match."""
    _require_project(db, project_id)
    if not isinstance(question_id, int) or question_id <= 0:
        raise LookupError(f"Invalid question ID: {question_id}")

    question = db.get(ClarificationQuestion, question_id)
    if question is None or question.project_id != project_id:
        raise LookupError(
            f"Question with ID {question_id} was not found for project {project_id}."
        )
    return question


def create_project(
    db: Session,
    original_description: str,
    user_id: int | None = None,
    name: str | None = None,
) -> Project:
    """Create and persist a new project record."""
    if not isinstance(original_description, str) or not original_description.strip():
        raise ValueError("Project original_description must not be empty.")

    cleaned_name = derive_project_title(original_description, name)

    project = Project(
        name=cleaned_name,
        original_description=original_description,
        user_id=user_id,
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


def delete_project(db: Session, project_id: int) -> None:
    """Delete a project and cascade to all related analysis, form, and report records."""
    project = _require_project(db, project_id)
    db.delete(project)
    db.commit()


def _compute_project_progress(project: Project) -> tuple[str, str, int, int]:
    """Derive current workflow stage, resume route, progress %, and response count."""
    responses_count = sum(len(f.responses) for f in project.clarification_forms)

    if project.execution_report is not None:
        return "Execution report generated", f"/projects/{project.id}/report", 100, responses_count

    if project.reanalysis_results:
        return "Reanalysis completed", f"/projects/{project.id}/reanalysis", 88, responses_count

    if responses_count > 0:
        return "Responses received", f"/projects/{project.id}/responses", 75, responses_count

    has_active_link = any(f.is_link_active and f.public_token for f in project.clarification_forms)
    if has_active_link:
        return "Awaiting client response", f"/projects/{project.id}/form", 62, 0

    if project.clarification_forms:
        return "Client form generated", f"/projects/{project.id}/form", 50, 0

    has_approved_question = any(
        (q.status or "").strip().lower() == "approved" for q in project.clarification_questions
    )
    if has_approved_question:
        return "Questions approved", f"/projects/{project.id}/form", 38, 0

    has_rejected_question = any(
        (q.status or "").strip().lower() == "rejected" for q in project.clarification_questions
    )
    all_reqs_reviewed = bool(project.requirements) and all(
        (r.validation_status or "").strip().lower() in {"supported", "confirmed", "confirmed by client"}
        for r in project.requirements
    )
    if has_rejected_question or all_reqs_reviewed:
        return "Requirements reviewed", f"/projects/{project.id}/questions", 26, 0

    if project.requirements or project.missing_information or project.clarification_questions:
        return "Analysis completed", f"/projects/{project.id}/analysis", 15, 0

    return "Draft", f"/projects/{project.id}/analysis", 5, 0


def list_user_projects(
    db: Session,
    user_id: int,
    search: str | None = None,
    status: str | None = None,
    sort_by: str = "updated_at",
    order: str = "desc",
) -> list[dict[str, Any]]:
    """List projects belonging to a specific user with optional search, status filter, and sorting."""
    stmt = (
        select(Project)
        .where(Project.user_id == user_id)
        .options(
            selectinload(Project.requirements),
            selectinload(Project.missing_information),
            selectinload(Project.clarification_questions),
            selectinload(Project.clarification_forms).selectinload(ClarificationForm.responses),
            selectinload(Project.reanalysis_results),
            selectinload(Project.execution_report),
        )
    )
    projects = list(db.scalars(stmt).all())

    summaries: list[dict[str, Any]] = []
    search_q = (search or "").strip().lower()
    status_q = (status or "").strip().lower()

    for proj in projects:
        proj_status, next_route, progress_pct, responses_count = _compute_project_progress(proj)
        if search_q:
            haystack = f"{proj.name} {proj.original_description}".lower()
            if search_q not in haystack:
                continue
        if status_q and status_q != "all" and proj_status.lower() != status_q:
            continue

        summaries.append(
            {
                "id": proj.id,
                "name": proj.name,
                "original_description": proj.original_description,
                "status": proj_status,
                "next_route": next_route,
                "progress_percent": progress_pct,
                "requirements_count": len(proj.requirements),
                "questions_count": len(proj.clarification_questions),
                "responses_count": responses_count,
                "has_report": proj.execution_report is not None,
                "created_at": proj.created_at,
                "updated_at": proj.updated_at,
            }
        )

    reverse = order.lower() != "asc"
    if sort_by == "name":
        summaries.sort(key=lambda x: x["name"].lower(), reverse=reverse)
    elif sort_by == "created_at":
        summaries.sort(key=lambda x: x["created_at"], reverse=reverse)
    else:
        summaries.sort(key=lambda x: x["updated_at"], reverse=reverse)

    return summaries


def get_project_by_id(db: Session, project_id: int) -> Project | None:
    """Retrieve a project by its ID, returning None for invalid or missing IDs."""
    if not isinstance(project_id, int) or project_id <= 0:
        return None
    return db.get(Project, project_id)


def save_requirements(
    db: Session,
    project_id: int,
    requirements: list[dict[str, Any]],
) -> list[Requirement]:
    """Persist validated/extracted requirements for an existing project, avoiding duplicates."""
    _require_project(db, project_id)

    existing_texts = {
        row.strip().lower()
        for row in db.scalars(
            select(Requirement.requirement_text).where(
                Requirement.project_id == project_id
            )
        )
    }

    created: list[Requirement] = []
    for item in requirements:
        text = str(item.get("requirement_text") or item.get("statement") or "").strip()
        if not text or text.lower() in existing_texts:
            continue

        existing_texts.add(text.lower())
        req = Requirement(
            project_id=project_id,
            requirement_text=text,
            category=str(item.get("category") or "Unclear"),
            priority=normalize_question_priority(item.get("priority")),
            validation_status=str(
                item.get("validation_status") or item.get("status") or "Needs Review"
            ),
            supporting_evidence=str(
                item.get("supporting_evidence") or item.get("source_sentence") or ""
            ),
            validation_reason=str(
                item.get("validation_reason")
                or item.get("explanation")
                or item.get("reason")
                or ""
            ),
        )
        db.add(req)
        created.append(req)

    if created:
        db.commit()
        for req in created:
            db.refresh(req)

    return created


def save_missing_information(
    db: Session,
    project_id: int,
    missing_items: list[dict[str, Any]],
) -> list[MissingInformation]:
    """Persist detected missing-information items for an existing project, avoiding duplicates."""
    _require_project(db, project_id)

    existing_keys = {
        (cat.strip().lower(), desc.strip().lower())
        for cat, desc in db.execute(
            select(MissingInformation.category, MissingInformation.description).where(
                MissingInformation.project_id == project_id
            )
        ).all()
    }

    created: list[MissingInformation] = []
    for item in missing_items:
        category = str(item.get("category") or "").strip()
        description = str(item.get("description") or item.get("item") or "").strip()
        if not category or not description:
            continue

        dedup_key = (category.lower(), description.lower())
        if dedup_key in existing_keys:
            continue

        existing_keys.add(dedup_key)
        record = MissingInformation(
            project_id=project_id,
            category=category,
            description=description,
            reason=str(item.get("reason") or ""),
            suggested_question=str(item.get("suggested_question") or ""),
            supporting_context=str(item.get("supporting_context") or ""),
        )
        db.add(record)
        created.append(record)

    if created:
        db.commit()
        for record in created:
            db.refresh(record)

    return created


def save_clarification_questions(
    db: Session,
    project_id: int,
    questions: list[dict[str, Any]],
    requirement_id_map: dict[str, int] | None = None,
) -> list[ClarificationQuestion]:
    """Persist clarification questions for an existing project, avoiding duplicates."""
    _require_project(db, project_id)

    existing_questions = {
        q.strip().lower()
        for q in db.scalars(
            select(ClarificationQuestion.question_text).where(
                ClarificationQuestion.project_id == project_id
            )
        )
    }

    created: list[ClarificationQuestion] = []
    for item in questions:
        question_text = str(item.get("question_text") or item.get("question") or "").strip()
        if not question_text or question_text.lower() in existing_questions:
            continue

        raw_rel_id = item.get("related_requirement_id")
        resolved_req_id: int | None = None
        if isinstance(raw_rel_id, int):
            if db.get(Requirement, raw_rel_id) is not None:
                resolved_req_id = raw_rel_id
        elif isinstance(raw_rel_id, str) and requirement_id_map:
            resolved_req_id = requirement_id_map.get(raw_rel_id)

        raw_status = str(item.get("status") or "Pending")
        normalized_status = _normalize_question_status(raw_status)
        normalized_priority = normalize_question_priority(item.get("priority"))
        options = item.get("options")
        options_json = json.dumps(options) if isinstance(options, list) and options else None
        existing_questions.add(question_text.lower())
        record = ClarificationQuestion(
            project_id=project_id,
            related_requirement_id=resolved_req_id,
            question_text=question_text,
            reason=str(item.get("reason") or ""),
            field_type=str(item.get("field_type") or "Short text"),
            options_json=options_json,
            priority=normalized_priority,
            status=normalized_status,
        )
        db.add(record)
        created.append(record)

    if created:
        db.commit()
        for record in created:
            db.refresh(record)

    return created


def get_project_analysis_data(db: Session, project_id: int) -> dict[str, Any] | None:
    """Retrieve a project and all related analysis records, or None if not found."""
    if not isinstance(project_id, int) or project_id <= 0:
        return None

    stmt = (
        select(Project)
        .where(Project.id == project_id)
        .options(
            selectinload(Project.requirements),
            selectinload(Project.missing_information),
            selectinload(Project.clarification_questions),
            selectinload(Project.requirement_baseline),
        )
    )
    project = db.scalars(stmt).first()
    if project is None:
        return None

    reqs = list(project.requirements)
    return {
        "project": project,
        "requirements": reqs,
        "missing_information": list(project.missing_information),
        "clarification_questions": list(project.clarification_questions),
        "impact_tracking": compute_post_approval_impact(
            project.requirement_baseline, reqs
        ),
    }


def _question_priority_order():
    return case(
        (ClarificationQuestion.priority == "High", 0),
        (ClarificationQuestion.priority == "Medium", 1),
        (ClarificationQuestion.priority == "Low", 2),
        else_=1,
    )


def get_project_questions(
    db: Session,
    project_id: int,
    status: str | None = None,
) -> list[ClarificationQuestion]:
    """Retrieve clarification questions for a project, prioritizing High->Low for approved sends."""
    _require_project(db, project_id)

    stmt = select(ClarificationQuestion).where(
        ClarificationQuestion.project_id == project_id
    )
    if status is not None:
        normalized_status = _normalize_question_status(status)
        stmt = stmt.where(ClarificationQuestion.status == normalized_status)
        if normalized_status == "Approved":
            stmt = stmt.order_by(
                _question_priority_order().asc(),
                ClarificationQuestion.id.asc(),
            )
        else:
            stmt = stmt.order_by(ClarificationQuestion.id.asc())
    else:
        stmt = stmt.order_by(ClarificationQuestion.id.asc())

    return list(db.scalars(stmt).all())


def add_custom_question(
    db: Session,
    project_id: int,
    question_text: str,
    reason: str = "Added by freelancer",
    related_requirement_id: int | None = None,
    field_type: str | None = None,
    options: list[str] | None = None,
    priority: str | None = None,
) -> ClarificationQuestion:
    """Add a custom clarification question to a project, preventing duplicates."""
    _require_project(db, project_id)

    cleaned_text = question_text.strip()
    if not cleaned_text:
        raise ValueError("Question text must not be empty.")

    existing = {
        q.strip().lower()
        for q in db.scalars(
            select(ClarificationQuestion.question_text).where(
                ClarificationQuestion.project_id == project_id
            )
        )
    }
    if cleaned_text.lower() in existing:
        raise ValueError("A duplicate clarification question already exists for this project.")

    if related_requirement_id is not None:
        req = db.get(Requirement, related_requirement_id)
        if req is None or req.project_id != project_id:
            raise ValueError(
                f"Related requirement ID {related_requirement_id} does not belong to project {project_id}."
            )

    clean_options = [opt.strip() for opt in (options or []) if isinstance(opt, str) and opt.strip()]
    options_json = json.dumps(clean_options) if clean_options else None

    resolved_field_type = field_type
    if not resolved_field_type:
        from app.forms.form_generator import determine_field_type

        resolved_field_type = determine_field_type(cleaned_text, options=clean_options or None)

    record = ClarificationQuestion(
        project_id=project_id,
        related_requirement_id=related_requirement_id,
        question_text=cleaned_text,
        reason=reason.strip() or "Added by freelancer",
        field_type=resolved_field_type,
        options_json=options_json,
        priority=normalize_question_priority(priority),
        status="Pending",
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def update_question_text(
    db: Session,
    project_id: int,
    question_id: int,
    question_text: str,
    field_type: str | None = None,
    options: list[str] | None = None,
    priority: str | None = None,
) -> ClarificationQuestion:
    """Edit the text (and optionally type/options) of an existing project question."""
    question = _get_project_question(db, project_id, question_id)

    cleaned_text = question_text.strip()
    if not cleaned_text:
        raise ValueError("Question text must not be empty.")

    duplicate = db.scalars(
        select(ClarificationQuestion.id).where(
            ClarificationQuestion.project_id == project_id,
            ClarificationQuestion.id != question_id,
        )
    ).all()
    if duplicate:
        other_texts = {
            q.strip().lower()
            for q in db.scalars(
                select(ClarificationQuestion.question_text).where(
                    ClarificationQuestion.project_id == project_id,
                    ClarificationQuestion.id != question_id,
                )
            )
        }
        if cleaned_text.lower() in other_texts:
            raise ValueError("A duplicate clarification question already exists for this project.")

    question.question_text = cleaned_text
    if field_type is not None:
        question.field_type = field_type
    if options is not None:
        clean_options = [opt.strip() for opt in options if isinstance(opt, str) and opt.strip()]
        question.options_json = json.dumps(clean_options) if clean_options else None
    if priority is not None:
        question.priority = normalize_question_priority(priority)
    db.commit()
    db.refresh(question)
    return question


def update_question_priority(
    db: Session,
    project_id: int,
    question_id: int,
    priority: str,
) -> ClarificationQuestion:
    """Update the priority (High, Medium, Low) of a project question."""
    question = _get_project_question(db, project_id, question_id)
    question.priority = normalize_question_priority(priority)
    db.commit()
    db.refresh(question)
    return question


def update_question_status(
    db: Session,
    project_id: int,
    question_id: int,
    status: str,
) -> ClarificationQuestion:
    """Update the review status (Pending, Approved, Rejected) of a project question."""
    question = _get_project_question(db, project_id, question_id)
    question.status = _normalize_question_status(status)
    db.commit()
    db.refresh(question)
    return question


def update_all_question_statuses(
    db: Session,
    project_id: int,
    status: str,
) -> list[ClarificationQuestion]:
    """Bulk-update the review status of all clarification questions in a project."""
    normalized_status = _normalize_question_status(status)
    questions = get_project_questions(db, project_id)
    changed = False
    for question in questions:
        if question.status != normalized_status:
            question.status = normalized_status
            changed = True
    if changed:
        db.commit()
        for question in questions:
            db.refresh(question)
    return questions


def add_project_requirement(
    db: Session,
    project_id: int,
    requirement_text: str,
    category: str = "Functional",
    priority: str = "Medium",
    validation_status: str = "Supported",
    supporting_evidence: str | None = None,
) -> Requirement:
    """Create a new requirement for an existing project."""
    _require_project(db, project_id)
    cleaned_text = (requirement_text or "").strip()
    if not cleaned_text:
        raise ValueError("Requirement text must not be empty.")

    evidence = (supporting_evidence or "").strip() or "Added manually during requirement review."
    req = Requirement(
        project_id=project_id,
        requirement_text=cleaned_text,
        category=(category or "Functional").strip() or "Functional",
        priority=normalize_question_priority(priority),
        validation_status=(validation_status or "Supported").strip() or "Supported",
        supporting_evidence=evidence,
        validation_reason="Added or updated during requirement review.",
    )
    db.add(req)
    db.commit()
    db.refresh(req)
    return req


def update_project_requirement(
    db: Session,
    project_id: int,
    requirement_id: int,
    *,
    requirement_text: str | None = None,
    category: str | None = None,
    priority: str | None = None,
    validation_status: str | None = None,
) -> Requirement:
    """Edit an existing requirement's text, category, priority, or status."""
    _require_project(db, project_id)
    req = db.get(Requirement, requirement_id)
    if req is None or req.project_id != project_id:
        raise LookupError(
            f"Requirement with ID {requirement_id} was not found for project {project_id}."
        )

    if requirement_text is not None:
        cleaned = requirement_text.strip()
        if not cleaned:
            raise ValueError("Requirement text must not be empty.")
        req.requirement_text = cleaned
    if category is not None and category.strip():
        req.category = category.strip()
    if priority is not None:
        req.priority = normalize_question_priority(priority)
    if validation_status is not None and validation_status.strip():
        req.validation_status = validation_status.strip()

    db.commit()
    db.refresh(req)
    return req


def delete_project_requirement(
    db: Session,
    project_id: int,
    requirement_id: int,
) -> None:
    """Delete a requirement belonging to a project."""
    _require_project(db, project_id)
    req = db.get(Requirement, requirement_id)
    if req is None or req.project_id != project_id:
        raise LookupError(
            f"Requirement with ID {requirement_id} was not found for project {project_id}."
        )
    db.delete(req)
    db.commit()


def delete_question(
    db: Session,
    project_id: int,
    question_id: int,
) -> None:
    """Delete a clarification question belonging to a project."""
    question = _get_project_question(db, project_id, question_id)
    db.delete(question)
    db.commit()
