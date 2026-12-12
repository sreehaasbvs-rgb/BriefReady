import json
import re
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.project import Project, Requirement, RequirementBaseline

CANONICAL_ROADMAP_TASKS: tuple[dict[str, str], ...] = (
    {"task_id": "T-01", "title": "Project foundation and database"},
    {"task_id": "T-02", "title": "Authentication and user management"},
    {"task_id": "T-03", "title": "Core application features"},
    {"task_id": "T-04", "title": "Domain-specific workflows"},
    {"task_id": "T-05", "title": "Testing, security and deployment"},
)

_TASK_TITLE_BY_ID: dict[str, str] = {
    t["task_id"]: t["title"] for t in CANONICAL_ROADMAP_TASKS
}

_T01_FOUNDATION_RE = re.compile(
    r"\b(?:database|schema|data\s+model|table|sql|sqlite|postgres(?:ql)?|mysql|mongodb|"
    r"migration|migrate|import|legacy|inventory|stock|storage|upload|files?|csv|excel|tally|architecture)\b",
    re.IGNORECASE,
)
_T02_AUTH_RE = re.compile(
    r"\b(?:auth(?:entication)?|log\s*in|login|sign\s*up|register|registration|otp|"
    r"password|sso|oauth|jwt|roles?|permissions?|rbac|access\s+control|user\s+accounts?|admin\s+access)\b",
    re.IGNORECASE,
)
_T03_CORE_RE = re.compile(
    r"\b(?:menu|catalog|products?|items?|prices?|pricing|location|hours|profile|listing|"
    r"admin\s+dashboard|dashboard|manage|update|edit|view|display|show|browse|search|"
    r"filter|order|checkout|cart|book|booking|reserve|schedule|appointment|pickup|"
    r"ui|ux|design|layout|theme|responsive|mobile-?friendly|dark\s+mode|light\s+mode)\b",
    re.IGNORECASE,
)
_T04_DOMAIN_RE = re.compile(
    r"\b(?:pay|payment|payments|upi|stripe|paypal|razorpay|credit\s+card|debit\s+card|"
    r"cash\s+on\s+delivery|cod|net\s+banking|whatsapp|sms|email|notify|notification|"
    r"webhook|integrat\w*|api|sync|coupon|discount|voucher|fast\s+delivery|express\s+delivery|"
    r"delivery\s+sla|radius|tracking|workflow|analytics|report|export|invoice)\b",
    re.IGNORECASE,
)
_T05_SECURITY_DEPLOY_RE = re.compile(
    r"\b(?:security|privacy|sensitive|personal|health|financial|encrypt\w*|ssl|tls|https|"
    r"gdpr|hipaa|soc\s*2|compliance|compliant|uptime|latency|speed|fast|performance|"
    r"scalable|scalability|traffic|concurrent|hosting|domain|server|aws|gcp|azure|cloud|"
    r"deploy\w*|docker|kubernetes|backup|audit|testing|test)\b",
    re.IGNORECASE,
)


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _serialize_snapshot_item(req: Requirement) -> dict[str, Any]:
    return {
        "id": req.id,
        "requirement_text": req.requirement_text,
        "category": req.category,
        "priority": getattr(req, "priority", "Medium") or "Medium",
        "validation_status": req.validation_status,
    }


def _map_single_state_to_task_ids(
    requirement_text: str,
    category: str,
    priority: str = "Medium",
) -> list[tuple[str, str]]:
    """Deterministically map a requirement state to affected (task_id, rule_reason) pairs."""
    text = (requirement_text or "").strip()
    cat = (category or "Functional").strip()
    prio = (priority or "Medium").strip()
    hits: dict[str, str] = {}

    if _T01_FOUNDATION_RE.search(text) or cat == "Technical":
        hits["T-01"] = "Affects data model, storage, or project foundation"
    if _T02_AUTH_RE.search(text):
        hits["T-02"] = "Affects user authentication, accounts, or role permissions"
    if _T03_CORE_RE.search(text) or cat in {"Functional", "UI/UX"}:
        hits["T-03"] = "Affects core application features or UI/UX flows"
    if _T04_DOMAIN_RE.search(text) or cat in {"Business", "Technical"}:
        hits["T-04"] = "Affects domain-specific workflows, payments, or integrations"
    if (
        _T05_SECURITY_DEPLOY_RE.search(text)
        or cat in {"Non-functional", "Infrastructure", "Constraint"}
        or prio == "High"
    ):
        hits["T-05"] = "Affects security, testing, compliance, or deployment configuration"

    if not hits:
        hits["T-03"] = "Affects core application features"

    return [(tid, hits[tid]) for tid in sorted(hits)]


def _map_diff_to_tasks(
    change_type: str,
    before: dict[str, Any] | None,
    after: dict[str, Any] | None,
) -> list[tuple[str, str]]:
    """Map a before/after diff entry to affected roadmap tasks T-01..T-05."""
    combined: dict[str, str] = {}
    for state in (before, after):
        if state is None:
            continue
        for tid, base_reason in _map_single_state_to_task_ids(
            state.get("requirement_text", ""),
            state.get("category", "Functional"),
            state.get("priority", "Medium"),
        ):
            combined.setdefault(tid, base_reason)

    # Category or priority change also guarantees verification/testing coverage when applicable
    if before and after:
        if before.get("category") != after.get("category") or before.get("priority") != after.get("priority"):
            combined.setdefault(
                "T-05",
                "Requirement classification or priority change requires regression testing",
            )
        if change_type == "modified" and any(
            k in f"{before.get('requirement_text', '')} {after.get('requirement_text', '')}".lower()
            for k in ("database", "schema", "storage", "model", "table")
        ):
            combined.setdefault("T-01", "Affects database schema or project foundation")

    if change_type in {"added", "removed"} and not combined:
        combined["T-03"] = f"Requirement {change_type} impacts core feature scope"

    return [(tid, combined[tid]) for tid in sorted(combined)]


def _format_diff_summary(diff_entry: dict[str, Any]) -> str:
    req_label = f"REQ-{int(diff_entry['requirement_id']):03d}"
    ctype = diff_entry["change_type"]
    before = diff_entry.get("before")
    after = diff_entry.get("after")

    if ctype == "added" and after:
        return f"{req_label} added: '{after['requirement_text']}'"
    if ctype == "removed" and before:
        return f"{req_label} removed: '{before['requirement_text']}'"
    if ctype == "modified" and before and after:
        changed = ", ".join(diff_entry.get("changed_fields") or [])
        parts: list[str] = []
        if before.get("requirement_text") != after.get("requirement_text"):
            parts.append(f"'{before['requirement_text']}' -> '{after['requirement_text']}'")
        if before.get("category") != after.get("category"):
            parts.append(f"category {before['category']} -> {after['category']}")
        if before.get("priority") != after.get("priority"):
            parts.append(f"priority {before['priority']} -> {after['priority']}")
        detail = "; ".join(parts) if parts else changed
        return f"{req_label} modified ({changed}): {detail}"
    return f"{req_label} {ctype}"


def compute_post_approval_impact(
    baseline: RequirementBaseline | None,
    current_requirements: list[Requirement],
) -> dict[str, Any]:
    """Compute structured before/after diffs since sign-off and map to T-01..T-05."""
    if baseline is None:
        return {
            "has_baseline": False,
            "approved_at": None,
            "signed_off_by": None,
            "has_post_approval_changes": False,
            "total_changes": 0,
            "diff": {
                "added": [],
                "modified": [],
                "removed": [],
            },
            "impacted_tasks": [],
        }

    baseline_items: list[dict[str, Any]] = json.loads(baseline.snapshot_json or "[]")
    baseline_by_id: dict[int, dict[str, Any]] = {
        int(item["id"]): item for item in baseline_items if "id" in item
    }
    current_by_id: dict[int, Requirement] = {req.id: req for req in current_requirements}

    added: list[dict[str, Any]] = []
    modified: list[dict[str, Any]] = []
    removed: list[dict[str, Any]] = []

    task_accum: dict[str, dict[str, Any]] = {}

    def _register_diff(entry: dict[str, Any], task_pairs: list[tuple[str, str]]) -> None:
        summary = _format_diff_summary(entry)
        for tid, rule_reason in task_pairs:
            bucket = task_accum.setdefault(
                tid,
                {
                    "task_id": tid,
                    "title": _TASK_TITLE_BY_ID.get(tid, tid),
                    "reasons": [],
                    "rule_reasons": [],
                    "requirement_ids": [],
                    "change_types": [],
                    "changes": [],
                },
            )
            if summary not in bucket["reasons"]:
                bucket["reasons"].append(summary)
            if rule_reason not in bucket["rule_reasons"]:
                bucket["rule_reasons"].append(rule_reason)
            if entry["requirement_id"] not in bucket["requirement_ids"]:
                bucket["requirement_ids"].append(entry["requirement_id"])
            if entry["change_type"] not in bucket["change_types"]:
                bucket["change_types"].append(entry["change_type"])
            bucket["changes"].append(
                {
                    "requirement_id": entry["requirement_id"],
                    "change_type": entry["change_type"],
                    "before": entry.get("before"),
                    "after": entry.get("after"),
                    "changed_fields": entry.get("changed_fields", []),
                    "summary": summary,
                }
            )

    # Check modified & added requirements
    for req_id in sorted(current_by_id):
        cur = current_by_id[req_id]
        cur_state = {
            "requirement_text": cur.requirement_text,
            "category": cur.category,
            "priority": getattr(cur, "priority", "Medium") or "Medium",
        }
        base = baseline_by_id.get(req_id)
        if base is None:
            task_pairs = _map_diff_to_tasks("added", None, cur_state)
            entry = {
                "requirement_id": req_id,
                "change_type": "added",
                "changed_fields": ["added"],
                "before": None,
                "after": cur_state,
                "impacted_task_ids": [t for t, _ in task_pairs],
                "reason": "; ".join(f"{t} ({r})" for t, r in task_pairs),
            }
            added.append(entry)
            _register_diff(entry, task_pairs)
            continue

        base_state = {
            "requirement_text": base.get("requirement_text", ""),
            "category": base.get("category", "Functional"),
            "priority": base.get("priority", "Medium") or "Medium",
        }
        changed_fields: list[str] = []
        if base_state["requirement_text"] != cur_state["requirement_text"]:
            changed_fields.append("requirement_text")
        if base_state["category"] != cur_state["category"]:
            changed_fields.append("category")
        if base_state["priority"] != cur_state["priority"]:
            changed_fields.append("priority")

        if changed_fields:
            task_pairs = _map_diff_to_tasks("modified", base_state, cur_state)
            entry = {
                "requirement_id": req_id,
                "change_type": "modified",
                "changed_fields": changed_fields,
                "before": base_state,
                "after": cur_state,
                "impacted_task_ids": [t for t, _ in task_pairs],
                "reason": "; ".join(f"{t} ({r})" for t, r in task_pairs),
            }
            modified.append(entry)
            _register_diff(entry, task_pairs)

    # Check removed requirements
    for req_id in sorted(baseline_by_id):
        if req_id not in current_by_id:
            base = baseline_by_id[req_id]
            base_state = {
                "requirement_text": base.get("requirement_text", ""),
                "category": base.get("category", "Functional"),
                "priority": base.get("priority", "Medium") or "Medium",
            }
            task_pairs = _map_diff_to_tasks("removed", base_state, None)
            entry = {
                "requirement_id": req_id,
                "change_type": "removed",
                "changed_fields": ["removed"],
                "before": base_state,
                "after": None,
                "impacted_task_ids": [t for t, _ in task_pairs],
                "reason": "; ".join(f"{t} ({r})" for t, r in task_pairs),
            }
            removed.append(entry)
            _register_diff(entry, task_pairs)

    impacted_tasks = [
        {
            "task_id": bucket["task_id"],
            "title": bucket["title"],
            "reason": "; ".join(bucket["reasons"]),
            "rule_reasons": bucket["rule_reasons"],
            "requirement_ids": bucket["requirement_ids"],
            "change_types": bucket["change_types"],
            "changes": bucket["changes"],
        }
        for _, bucket in sorted(task_accum.items())
    ]

    total_changes = len(added) + len(modified) + len(removed)
    return {
        "has_baseline": True,
        "approved_at": baseline.approved_at.isoformat() if baseline.approved_at else None,
        "signed_off_by": baseline.signed_off_by,
        "has_post_approval_changes": total_changes > 0,
        "total_changes": total_changes,
        "diff": {
            "added": added,
            "modified": modified,
            "removed": removed,
        },
        "impacted_tasks": impacted_tasks,
    }


def approve_project_baseline(
    db: Session,
    project_id: int,
    signed_off_by: str | None = None,
) -> dict[str, Any]:
    """Capture or refresh the signed-off baseline snapshot of a project's requirements."""
    project = db.get(Project, project_id)
    if project is None:
        raise LookupError(f"Project with ID {project_id} was not found.")

    reqs = list(
        db.scalars(
            select(Requirement)
            .where(Requirement.project_id == project_id)
            .order_by(Requirement.id.asc())
        ).all()
    )
    if not reqs:
        raise ValueError(f"Project {project_id} has no requirements to approve as a baseline.")

    snapshot = [_serialize_snapshot_item(r) for r in reqs]
    now = _utc_now()
    existing = db.scalars(
        select(RequirementBaseline).where(RequirementBaseline.project_id == project_id)
    ).first()
    if existing is not None:
        existing.snapshot_json = json.dumps(snapshot)
        existing.signed_off_by = signed_off_by or existing.signed_off_by
        existing.approved_at = now
        existing.updated_at = now
        record = existing
    else:
        record = RequirementBaseline(
            project_id=project_id,
            signed_off_by=signed_off_by,
            snapshot_json=json.dumps(snapshot),
            approved_at=now,
            updated_at=now,
        )
        db.add(record)

    db.commit()
    db.refresh(record)
    return compute_post_approval_impact(record, reqs)


def get_project_impact_tracking(db: Session, project_id: int) -> dict[str, Any]:
    """Retrieve the current post-approval diff and impacted roadmap tasks for a project."""
    project = db.get(Project, project_id)
    if project is None:
        raise LookupError(f"Project with ID {project_id} was not found.")

    baseline = db.scalars(
        select(RequirementBaseline).where(RequirementBaseline.project_id == project_id)
    ).first()
    reqs = list(
        db.scalars(
            select(Requirement)
            .where(Requirement.project_id == project_id)
            .order_by(Requirement.id.asc())
        ).all()
    )
    return compute_post_approval_impact(baseline, reqs)


def annotate_report_tasks_with_impact(
    development_tasks: list[dict[str, Any]],
    impact_tracking: dict[str, Any],
) -> list[dict[str, Any]]:
    """Annotate generated roadmap tasks with post-approval impact badges and summaries."""
    if not impact_tracking or not impact_tracking.get("has_post_approval_changes"):
        return development_tasks

    impact_by_id = {
        item["task_id"]: item for item in (impact_tracking.get("impacted_tasks") or [])
    }

    # Match both by canonical task_id (T-01..T-05) and by fallback phase/title semantics
    # when a shorter project has fewer than 5 tasks (e.g. T-04 is Verification & Deployment)
    annotated: list[dict[str, Any]] = []
    matched_ids: set[str] = set()
    for task in development_tasks:
        t_copy = dict(task)
        tid = str(t_copy.get("task_id") or "")
        impact = impact_by_id.get(tid)

        # Semantic fallback if T-05 impact belongs on a project's Verification & Deployment task
        if impact is None and "T-05" in impact_by_id and "verification" in str(t_copy.get("phase") or "").lower():
            impact = impact_by_id["T-05"]
        if impact is None and "T-04" in impact_by_id and (
            "integrations" in str(t_copy.get("phase") or "").lower()
            or "domain" in str(t_copy.get("title") or "").lower()
        ):
            impact = impact_by_id["T-04"]

        if impact is not None:
            matched_ids.add(impact["task_id"])
            t_copy["is_impacted"] = True
            t_copy["impact_reason"] = impact["reason"]
            t_copy["impact_changes"] = impact.get("changes", [])
        else:
            t_copy["is_impacted"] = False
        annotated.append(t_copy)

    # Ensure if an impacted canonical task (e.g. T-04 or T-05) had no exact row match,
    # map any unmatched impact onto T-03 (Core) or final Verification task so nothing is lost
    unmatched = [v for k, v in impact_by_id.items() if k not in matched_ids]
    if unmatched and annotated:
        fallback_target = annotated[-1]
        for task in annotated:
            if "core" in str(task.get("phase") or "").lower():
                fallback_target = task
                break
        existing_reasons = [fallback_target["impact_reason"]] if fallback_target.get("impact_reason") else []
        existing_changes = list(fallback_target.get("impact_changes") or [])
        for um in unmatched:
            if um["reason"] not in existing_reasons:
                existing_reasons.append(um["reason"])
            existing_changes.extend(um.get("changes") or [])
        fallback_target["is_impacted"] = True
        fallback_target["impact_reason"] = "; ".join(existing_reasons)
        fallback_target["impact_changes"] = existing_changes

    return annotated
