import json
import re
from typing import Any

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database.repository import get_project_analysis_data
from app.forms.response_service import get_project_form_responses
from app.models.project import ExecutionReport
from app.schemas.project import (
    ExecutionReportResponse,
    ExecutionReportSections,
)
from app.services.reanalysis_service import (
    get_latest_reanalysis,
    run_post_clarification_reanalysis,
)

_KNOWN_TECHNOLOGIES: tuple[str, ...] = (
    "Python",
    "FastAPI",
    "Django",
    "Flask",
    "React",
    "Next.js",
    "Vue",
    "Angular",
    "Node.js",
    "PostgreSQL",
    "SQLite",
    "MySQL",
    "MongoDB",
    "Redis",
    "Stripe",
    "PayPal",
    "Razorpay",
    "UPI",
    "OAuth",
    "SSO",
    "JWT",
    "AWS",
    "GCP",
    "Azure",
    "Vercel",
    "Netlify",
    "Docker",
    "Kubernetes",
    "HTTPS",
    "WhatsApp",
    "Google Calendar",
)

_UI_DESIGN_PATTERN = re.compile(
    r"\b(?:dark mode|light mode|minimalist|theme|color|palette|layout|mobile-?friendly|responsive|ui|ux|design|branding|logo|font)\b",
    re.IGNORECASE,
)

_CONSTRAINT_PATTERN = re.compile(
    r"\b(?:cannot|must not|without|only|deadline|launch|gdpr|hipaa|uptime|99(?:\.\d+)?%|budget|compliance)\b",
    re.IGNORECASE,
)


def _to_actionable_requirement(statement: str) -> tuple[str, bool]:
    """Convert raw Q->A client confirmation strings into actionable developer specs.

    Returns (actionable_text, is_excluded). Client questions never pass through verbatim.
    """
    cleaned = statement.strip()
    if cleaned.lower().startswith("client confirmed not required:"):
        topic = cleaned.split(":", 1)[1].strip().rstrip("?")
        topic = re.sub(
            r"^(?:do you need|will the platform handle|are there any)\s+",
            "",
            topic,
            flags=re.IGNORECASE,
        )
        return f"Out of scope (client confirmed not required): {topic}", True

    if cleaned.lower().startswith("client confirmed required:"):
        topic = cleaned.split(":", 1)[1].strip().rstrip("?")
        topic = re.sub(
            r"^(?:do you need|will the platform handle|are there any)\s+",
            "",
            topic,
            flags=re.IGNORECASE,
        )
        return f"Support {topic}", False

    if " -> " in cleaned:
        question_part, answer_part = cleaned.split(" -> ", 1)
        q_lower = question_part.lower()
        answer_clean = re.sub(r"^other:\s*", "", answer_part.strip(), flags=re.IGNORECASE).strip()

        if any(k in q_lower for k in ("pay", "payment")):
            return f"Support customer payments via {answer_clean}", False
        if any(k in q_lower for k in ("access the website", "sign in", "login", "account")):
            return f"Configure user access model: {answer_clean}", False
        if any(k in q_lower for k in ("access levels", "team members", "admins", "roles")):
            return f"Implement role and permission levels: {answer_clean}", False
        if any(k in q_lower for k in ("save or upload", "files", "storage")):
            return f"Support saving and storing: {answer_clean}", False
        if any(k in q_lower for k in ("receive updates", "notified", "notifications")):
            return f"Send customer notifications via {answer_clean}", False
        if any(k in q_lower for k in ("connected to", "tools or services", "integrat")):
            return f"Integrate external service(s): {answer_clean}", False
        if any(k in q_lower for k in ("domain", "hosting")):
            return f"Deployment and hosting configuration: {answer_clean}", False
        if any(k in q_lower for k in ("update the content", "after launch")):
            return f"Post-launch content workflow: {answer_clean}", False
        return f"Implement client-confirmed requirement: {answer_clean}", False

    if "?" in cleaned:
        stripped = re.sub(r"\?$", "", cleaned).strip()
        return f"Clarified scope item: {stripped}", False

    return cleaned, False


def _extract_explicit_technologies(
    evidence_sources: list[tuple[str, str]],
) -> list[dict[str, str]]:
    """Identify technologies explicitly supported by client-provided text."""
    found: list[dict[str, str]] = []
    seen: set[str] = set()

    for tech in _KNOWN_TECHNOLOGIES:
        pattern = re.compile(rf"\b{re.escape(tech)}\b", re.IGNORECASE)
        for text, source_label in evidence_sources:
            if pattern.search(text):
                key = tech.lower()
                if key not in seen:
                    seen.add(key)
                    found.append(
                        {
                            "technology": tech,
                            "evidence": source_label,
                        }
                    )
                break
    return found


def _serialize_report(record: ExecutionReport) -> ExecutionReportResponse:
    """Convert a persisted ExecutionReport ORM object into its Pydantic response."""
    sections = ExecutionReportSections.model_validate(json.loads(record.report_json))
    return ExecutionReportResponse(
        report_id=record.id,
        project_id=record.project_id,
        reanalysis_id=record.reanalysis_id,
        report_status=record.report_status,
        version=record.version,
        created_at=record.created_at,
        updated_at=record.updated_at,
        report=sections,
    )


def generate_execution_report(
    db: Session,
    project_id: int,
    project_name: str | None = None,
    regenerate: bool = False,
) -> ExecutionReportResponse:
    """Generate and persist a concise, developer-focused project execution blueprint."""
    analysis_data = get_project_analysis_data(db, project_id)
    if analysis_data is None:
        raise LookupError(f"Project with ID {project_id} was not found.")

    project = analysis_data["project"]
    initial_requirements = analysis_data["requirements"]
    initial_missing = analysis_data["missing_information"]
    initial_questions = analysis_data["clarification_questions"]

    if not initial_requirements and not initial_missing:
        raise ValueError(
            f"Project {project_id} has no analysis data. Run project analysis first."
        )

    existing_report = db.scalars(
        select(ExecutionReport).where(ExecutionReport.project_id == project_id)
    ).first()
    if existing_report is not None and not regenerate:
        raise FileExistsError(
            f"An execution report already exists for project {project_id}. "
            "Set regenerate=true to update it."
        )

    reanalysis = None
    try:
        reanalysis = get_latest_reanalysis(db, project_id)
    except LookupError:
        try:
            _, responses = get_project_form_responses(db, project_id)
            if responses:
                reanalysis = run_post_clarification_reanalysis(db, project_id)
        except LookupError:
            reanalysis = None

    functional_reqs: list[dict[str, Any]] = []
    non_functional_reqs: list[dict[str, Any]] = []
    ui_design_reqs: list[dict[str, str]] = []
    seen_ui: set[str] = set()
    evidence_sources: list[tuple[str, str]] = [
        (project.original_description, f"Original description: {project.original_description}")
    ]

    def _maybe_add_ui(text: str, evidence: str) -> None:
        if _UI_DESIGN_PATTERN.search(text):
            norm = text.strip().lower()
            if norm not in seen_ui:
                seen_ui.add(norm)
                ui_design_reqs.append({"requirement": text.strip(), "evidence": evidence})

    if reanalysis is not None:
        for req in reanalysis.updated_requirements:
            if req.get("validation_status") in {"Supported", "Confirmed"}:
                entry = {
                    "statement": req["requirement_text"],
                    "status": req["validation_status"],
                    "evidence": req["supporting_evidence"],
                    "client_clarification": req.get("client_clarification"),
                }
                if req.get("category") == "Non-functional":
                    non_functional_reqs.append(entry)
                elif req.get("category") == "Functional":
                    functional_reqs.append(entry)
                _maybe_add_ui(req["requirement_text"], req["supporting_evidence"])
                if req.get("client_clarification"):
                    _maybe_add_ui(
                        req["client_clarification"],
                        f"Client clarification: {req['client_clarification']}",
                    )

        for conf in reanalysis.newly_confirmed_requirements:
            actionable_stmt, is_excluded = _to_actionable_requirement(conf["statement"])
            entry = {
                "statement": actionable_stmt,
                "status": conf["status"],
                "evidence": conf["supporting_evidence"],
                "is_client_confirmed": True,
                "is_excluded": is_excluded,
            }
            if conf.get("category") == "Non-functional":
                non_functional_reqs.append(entry)
            else:
                functional_reqs.append(entry)
            _maybe_add_ui(actionable_stmt, conf["supporting_evidence"])

        for ref in reanalysis.client_response_references:
            evidence_sources.append(
                (
                    f"{ref['question_text']} {ref['answer']}",
                    f"Client response #{ref['response_id']}: {ref['answer']}",
                )
            )
            _maybe_add_ui(
                ref["answer"],
                f"Client response #{ref['response_id']} to '{ref['question_text']}'",
            )

        remaining_missing = reanalysis.remaining_missing_information
        unresolved_questions = reanalysis.updated_clarification_questions
        ai_recommendations = [
            {
                "label": "AI Recommendation",
                "is_client_confirmed": False,
                "category": rec.get("category", "General"),
                "recommendation": rec.get("recommendation", ""),
            }
            for rec in reanalysis.ai_recommendations
        ]
    else:
        for req in initial_requirements:
            if req.validation_status == "Supported":
                entry = {
                    "statement": req.requirement_text,
                    "status": req.validation_status,
                    "evidence": req.supporting_evidence,
                    "client_clarification": None,
                }
                if req.category == "Non-functional":
                    non_functional_reqs.append(entry)
                elif req.category == "Functional":
                    functional_reqs.append(entry)
                _maybe_add_ui(req.requirement_text, req.supporting_evidence)

        remaining_missing = [
            {
                "id": m.id,
                "category": m.category,
                "description": m.description,
                "reason": m.reason,
                "suggested_question": m.suggested_question,
            }
            for m in initial_missing
        ]
        unresolved_questions = [
            {
                "id": q.id,
                "question": q.question_text,
                "status": q.status,
                "reason": q.reason,
            }
            for q in initial_questions
            if q.status != "Rejected"
        ]
        ai_recommendations = [
            {
                "label": "AI Recommendation",
                "is_client_confirmed": False,
                "category": m.category,
                "recommendation": (
                    f"Clarify '{m.category}' ({m.description}) before finalizing estimates."
                ),
            }
            for m in initial_missing
        ]

    explicit_techs = _extract_explicit_technologies(evidence_sources)

    # 1. Project Overview (concise)
    project_overview = {
        "project_name": project_name.strip() if project_name and project_name.strip() else None,
        "summary": project.original_description,
    }

    # 2. Features to Implement
    active_functional = [r for r in functional_reqs if not r.get("is_excluded")]
    features_to_implement = [
        {
            "feature": r["statement"],
            "source": "Client-confirmed" if r.get("is_client_confirmed") else "Initial brief",
            "evidence": r["evidence"],
        }
        for r in active_functional
    ]

    # 5. Technical Requirements
    integration_and_data = [
        r
        for r in (active_functional + non_functional_reqs)
        if any(
            kw in r["statement"].lower()
            for kw in ("database", "storage", "api", "sync", "payment", "stripe", "paypal", "upi", "email", "integrat", "hosting")
        )
    ]
    technical_requirements = {
        "technologies": explicit_techs,
        "non_functional_requirements": non_functional_reqs,
        "integrations_and_data": integration_and_data,
        "unspecified_technical_details": [
            {
                "category": m["category"],
                "description": m["description"],
                "status": "Pending",
            }
            for m in remaining_missing
        ],
    }

    # 6. Deliverables
    deliverables = [
        {
            "deliverable": "Implemented Core Features",
            "scope": f"{len(active_functional)} confirmed functional requirement(s)",
        },
        {
            "deliverable": "Quality & Security Controls",
            "scope": f"{len(non_functional_reqs)} confirmed non-functional requirement(s)",
        },
        {
            "deliverable": "Automated Test & Deployment Package",
            "scope": "Verified endpoints, unit/integration tests, and environment config",
        },
    ]

    # 7. Development Tasks (ordered with dependencies, priorities, and descriptions)
    development_tasks: list[dict[str, Any]] = [
        {
            "task_id": "T-01",
            "phase": "Setup",
            "priority": "High",
            "title": "Set up project structure, database schema, and environment configuration",
            "description": "Initialize repository layout, persistence models, and local/staging configuration.",
            "dependencies": [],
            "order": 1,
        }
    ]
    order_counter = 2
    for feat in active_functional:
        development_tasks.append(
            {
                "task_id": f"T-{order_counter:02d}",
                "phase": "Feature Build",
                "priority": "High",
                "title": f"Implement: {feat['statement']}",
                "description": f"Build and verify capability grounded in: {feat['evidence']}",
                "dependencies": ["T-01"],
                "order": order_counter,
            }
        )
        order_counter += 1

    if non_functional_reqs:
        development_tasks.append(
            {
                "task_id": f"T-{order_counter:02d}",
                "phase": "Hardening",
                "priority": "Medium",
                "title": "Implement confirmed non-functional, security, and uptime requirements",
                "description": f"Enforce {len(non_functional_reqs)} confirmed quality and security constraint(s).",
                "dependencies": [t["task_id"] for t in development_tasks if t["phase"] == "Feature Build"] or ["T-01"],
                "order": order_counter,
            }
        )
        order_counter += 1

    development_tasks.append(
        {
            "task_id": f"T-{order_counter:02d}",
            "phase": "Verification",
            "priority": "Normal",
            "title": "Run end-to-end tests and review unresolved items with client",
            "description": "Verify implemented scope against confirmed requirements and close pending decisions.",
            "dependencies": [development_tasks[-1]["task_id"]],
            "order": order_counter,
        }
    )

    # 8. Dependencies and Constraints
    dependencies_and_constraints: list[dict[str, str]] = []
    for r in functional_reqs + non_functional_reqs:
        if _CONSTRAINT_PATTERN.search(r["statement"]):
            dependencies_and_constraints.append(
                {
                    "type": "Confirmed Constraint",
                    "description": r["statement"],
                    "evidence": r["evidence"],
                }
            )
    for m in remaining_missing:
        dependencies_and_constraints.append(
            {
                "type": "Pending Client Decision",
                "description": f"{m['category']}: {m['description']}",
                "evidence": "Unresolved missing information",
            }
        )

    # 9. Unresolved Decisions
    unresolved_decisions = {
        "unanswered_questions": unresolved_questions,
        "missing_decisions": remaining_missing,
    }

    # Actionable Checklist
    implementation_checklist = [
        {
            "item": f"Resolve {len(unresolved_questions)} unanswered question(s) and {len(remaining_missing)} missing decision(s)",
            "completed": len(unresolved_questions) == 0 and len(remaining_missing) == 0,
        },
        {
            "item": f"Build {len(functional_reqs)} confirmed functional requirement(s)",
            "completed": False,
        },
        {
            "item": f"Verify {len(non_functional_reqs)} non-functional requirement(s)",
            "completed": False,
        },
        {
            "item": "Complete integration testing and handoff",
            "completed": False,
        },
    ]

    sections = ExecutionReportSections(
        project_overview=project_overview,
        features_to_implement=features_to_implement,
        functional_requirements=functional_reqs,
        ui_and_design_requirements=ui_design_reqs,
        technical_requirements=technical_requirements,
        deliverables=deliverables,
        development_tasks=development_tasks,
        dependencies_and_constraints=dependencies_and_constraints,
        unresolved_decisions=unresolved_decisions,
        ai_recommendations=ai_recommendations,
        implementation_checklist=implementation_checklist,
    )

    serialized_json = sections.model_dump_json()

    try:
        if existing_report is not None:
            existing_report.reanalysis_id = (
                reanalysis.reanalysis_id if reanalysis is not None else None
            )
            existing_report.report_json = serialized_json
            existing_report.version += 1
            existing_report.report_status = "updated"
            record = existing_report
        else:
            record = ExecutionReport(
                project_id=project.id,
                reanalysis_id=reanalysis.reanalysis_id if reanalysis is not None else None,
                report_status="generated",
                report_json=serialized_json,
                version=1,
            )
            db.add(record)

        db.commit()
        db.refresh(record)
    except SQLAlchemyError as exc:
        db.rollback()
        raise RuntimeError("Failed to persist project execution report.") from exc

    return _serialize_report(record)


def get_project_report(db: Session, project_id: int) -> ExecutionReportResponse:
    """Retrieve the persisted execution report for a project."""
    analysis_data = get_project_analysis_data(db, project_id)
    if analysis_data is None:
        raise LookupError(f"Project with ID {project_id} was not found.")

    record = db.scalars(
        select(ExecutionReport).where(ExecutionReport.project_id == project_id)
    ).first()
    if record is None:
        raise LookupError(f"No execution report found for project {project_id}.")

    return _serialize_report(record)
