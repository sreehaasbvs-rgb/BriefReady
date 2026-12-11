import json
import re
from typing import Any

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.classification.classifier import classify_requirements
from app.database.repository import get_project_analysis_data
from app.extraction.missing_info import detect_missing_information
from app.forms.response_service import get_project_form_responses
from app.generation.question_generator import generate_clarification_questions
from app.models.project import ClarificationQuestion, ReanalysisResult
from app.schemas.project import PostClarificationReanalysisResponse

_UNCLEAR_ANSWER_PATTERN = re.compile(
    r"^(?:not sure|not sure yet|unsure|tbd|to be decided|idk|don't know|do not know|maybe|later|n/a|none|unknown)\.?$",
    re.IGNORECASE,
)


def _is_substantive_answer(answer: str) -> bool:
    """Return True if a client answer provides actionable clarification."""
    cleaned = answer.strip()
    if not cleaned:
        return False
    return not bool(_UNCLEAR_ANSWER_PATTERN.match(cleaned))


def _serialize_reanalysis(record: ReanalysisResult) -> PostClarificationReanalysisResponse:
    """Convert a persisted ReanalysisResult ORM object to its Pydantic response."""
    return PostClarificationReanalysisResponse(
        reanalysis_id=record.id,
        project_id=record.project_id,
        reanalysis_status=record.reanalysis_status,
        updated_requirements=json.loads(record.updated_requirements_json),
        newly_confirmed_requirements=json.loads(record.newly_confirmed_requirements_json),
        resolved_missing_information=json.loads(record.resolved_missing_information_json),
        remaining_missing_information=json.loads(record.remaining_missing_information_json),
        updated_clarification_questions=json.loads(
            record.updated_clarification_questions_json
        ),
        client_response_references=json.loads(record.client_response_references_json),
        ai_recommendations=json.loads(record.ai_recommendations_json),
        created_at=record.created_at,
    )


def run_post_clarification_reanalysis(
    db: Session,
    project_id: int,
) -> PostClarificationReanalysisResponse:
    """Reanalyse a project using its initial analysis and submitted client responses."""
    analysis_data = get_project_analysis_data(db, project_id)
    if analysis_data is None:
        raise LookupError(f"Project with ID {project_id} was not found.")

    project = analysis_data["project"]
    initial_requirements = analysis_data["requirements"]
    initial_missing = analysis_data["missing_information"]
    initial_questions: list[ClarificationQuestion] = analysis_data[
        "clarification_questions"
    ]

    form, responses = get_project_form_responses(db, project_id)
    if not responses:
        raise ValueError(
            f"Project {project_id} has no submitted client responses to reanalyze."
        )

    cq_by_id = {cq.id: cq for cq in initial_questions}
    response_refs: list[dict[str, Any]] = []
    responses_by_req_id: dict[int, list[dict[str, Any]]] = {}
    substantive_answers: list[dict[str, Any]] = []
    unresolved_answer_questions: list[dict[str, Any]] = []

    answered_form_qids: set[int] = set()
    for resp in responses:
        form_q = resp.question
        answered_form_qids.add(form_q.id)
        orig_cq = cq_by_id.get(form_q.clarification_question_id)
        rel_req_id = orig_cq.related_requirement_id if orig_cq else None

        ref = {
            "response_id": resp.id,
            "form_question_id": form_q.id,
            "clarification_question_id": form_q.clarification_question_id,
            "related_requirement_id": rel_req_id,
            "question_text": form_q.question_text,
            "answer": resp.answer,
            "submitted_at": resp.submitted_at.isoformat(),
        }
        response_refs.append(ref)

        if rel_req_id is not None:
            responses_by_req_id.setdefault(rel_req_id, []).append(ref)

        if _is_substantive_answer(resp.answer):
            substantive_answers.append(ref)
        else:
            unresolved_answer_questions.append(
                {
                    "id": f"REQ-UNRES-{form_q.id}",
                    "statement": form_q.question_text,
                    "category": "Unclear",
                    "source_sentence": form_q.question_text,
                    "status": "Needs Review",
                    "explanation": (
                        f"Client response '{resp.answer}' did not resolve the question."
                    ),
                }
            )

    # Check for any form questions that remained unanswered
    for form_q in form.form_questions:
        if form_q.id not in answered_form_qids:
            unresolved_answer_questions.append(
                {
                    "id": f"REQ-UNANS-{form_q.id}",
                    "statement": form_q.question_text,
                    "category": "Unclear",
                    "source_sentence": form_q.question_text,
                    "status": "Needs Review",
                    "explanation": "Question was not answered by the client.",
                }
            )

    # 1. Update requirements while preserving original evidence
    updated_requirements: list[dict[str, Any]] = []
    for req in initial_requirements:
        linked_refs = responses_by_req_id.get(req.id, [])
        substantive_linked = [
            r for r in linked_refs if _is_substantive_answer(r["answer"])
        ]

        updated_category = req.category
        updated_status = req.validation_status
        clarification_note: str | None = None

        if substantive_linked:
            combined_stmt = f"{req.requirement_text}. {substantive_linked[0]['answer']}"
            reclassified = classify_requirements(
                {
                    "original_text": project.original_description,
                    "requirements": [
                        {
                            "id": str(req.id),
                            "statement": combined_stmt,
                            "source_sentence": req.supporting_evidence,
                        }
                    ],
                }
            )["classified_requirements"]
            if reclassified and reclassified[0]["category"] != "Unclear":
                updated_category = reclassified[0]["category"]
            updated_status = "Confirmed"
            clarification_note = substantive_linked[0]["answer"]
        elif linked_refs:
            updated_status = "Needs Review"
            clarification_note = linked_refs[0]["answer"]

        updated_requirements.append(
            {
                "id": req.id,
                "requirement_text": req.requirement_text,
                "category": updated_category,
                "validation_status": updated_status,
                "supporting_evidence": req.supporting_evidence,
                "validation_reason": req.validation_reason,
                "client_clarification": clarification_note,
            }
        )

    # 2. Identify newly confirmed requirements from substantive client answers
    newly_confirmed_requirements: list[dict[str, Any]] = []
    for idx, ref in enumerate(substantive_answers, start=1):
        if ref["answer"].strip().lower() == "no":
            confirmed_text = f"Client confirmed not required: {ref['question_text']}"
        elif ref["answer"].strip().lower() == "yes":
            confirmed_text = f"Client confirmed required: {ref['question_text']}"
        else:
            confirmed_text = f"{ref['question_text']} -> {ref['answer']}"

        classified_new = classify_requirements(
            {
                "original_text": project.original_description,
                "requirements": [
                    {
                        "id": f"CONF-{idx:03d}",
                        "statement": confirmed_text,
                        "source_sentence": f"Client response #{ref['response_id']}: {ref['answer']}",
                    }
                ],
            }
        )["classified_requirements"]
        category = classified_new[0]["category"] if classified_new else "Unclear"

        newly_confirmed_requirements.append(
            {
                "id": f"CONF-{idx:03d}",
                "statement": confirmed_text,
                "category": category,
                "status": "Confirmed by Client",
                "is_client_confirmed": True,
                "source_response_id": ref["response_id"],
                "supporting_evidence": f"Client answered '{ref['answer']}' to '{ref['question_text']}'",
            }
        )

    # 3. Re-evaluate missing information with client answers
    combined_description = "\n".join(
        [project.original_description]
        + [f"{ref['question_text']} {ref['answer']}" for ref in substantive_answers]
    )
    re_detected_missing = detect_missing_information(combined_description)
    still_missing_categories = {
        m["category"] for m in re_detected_missing.get("missing_information") or []
    }

    resolved_missing: list[dict[str, Any]] = []
    remaining_missing: list[dict[str, Any]] = []

    for m in initial_missing:
        m_tokens = set(re.findall(r"[a-z0-9]+", m.suggested_question.lower()))
        matching_substantive = [
            ref
            for ref in substantive_answers
            if m.category.lower() in ref["question_text"].lower()
            or ref["question_text"].strip().lower() in m.suggested_question.lower()
            or (
                m_tokens
                and len(m_tokens & set(re.findall(r"[a-z0-9]+", ref["question_text"].lower())))
                / len(m_tokens)
                >= 0.55
            )
        ]
        if m.category not in still_missing_categories or matching_substantive:
            resolved_missing.append(
                {
                    "id": m.id,
                    "category": m.category,
                    "description": m.description,
                    "supporting_context": m.supporting_context,
                    "resolved_by_response_ids": [
                        r["response_id"] for r in matching_substantive
                    ],
                }
            )
        else:
            remaining_missing.append(
                {
                    "id": m.id,
                    "category": m.category,
                    "description": m.description,
                    "reason": m.reason,
                    "suggested_question": m.suggested_question,
                    "supporting_context": m.supporting_context,
                }
            )

    # 4. Generate additional clarification questions only for unresolved/remaining items
    follow_up_questions = generate_clarification_questions(
        validated={"validated_requirements": unresolved_answer_questions},
        missing_info={"missing_information": remaining_missing},
    )["questions"]

    # 5. Generate AI recommendations clearly separated from confirmed requirements
    ai_recommendations: list[dict[str, Any]] = []
    for rem in remaining_missing:
        ai_recommendations.append(
            {
                "type": "ai_recommendation",
                "is_client_confirmed": False,
                "category": rem["category"],
                "recommendation": (
                    f"Clarify '{rem['category']}' ({rem['description']}) before finalizing implementation estimates."
                ),
            }
        )
    if not ai_recommendations:
        ai_recommendations.append(
            {
                "type": "ai_recommendation",
                "is_client_confirmed": False,
                "category": "Planning",
                "recommendation": "All tracked clarification areas were addressed; review confirmed requirements with the client before development.",
            }
        )

    # 6. Persist reanalysis snapshot without overwriting historical records
    record = ReanalysisResult(
        project_id=project.id,
        form_id=form.id,
        reanalysis_status="completed",
        updated_requirements_json=json.dumps(updated_requirements),
        newly_confirmed_requirements_json=json.dumps(newly_confirmed_requirements),
        resolved_missing_information_json=json.dumps(resolved_missing),
        remaining_missing_information_json=json.dumps(remaining_missing),
        updated_clarification_questions_json=json.dumps(follow_up_questions),
        client_response_references_json=json.dumps(response_refs),
        ai_recommendations_json=json.dumps(ai_recommendations),
    )

    try:
        db.add(record)
        db.commit()
        db.refresh(record)
    except SQLAlchemyError as exc:
        db.rollback()
        raise RuntimeError("Failed to persist post-clarification reanalysis.") from exc

    return _serialize_reanalysis(record)


def get_latest_reanalysis(
    db: Session,
    project_id: int,
) -> PostClarificationReanalysisResponse:
    """Retrieve the latest post-clarification reanalysis result for a project."""
    analysis_data = get_project_analysis_data(db, project_id)
    if analysis_data is None:
        raise LookupError(f"Project with ID {project_id} was not found.")

    stmt = (
        select(ReanalysisResult)
        .where(ReanalysisResult.project_id == project_id)
        .order_by(ReanalysisResult.id.desc())
    )
    record = db.scalars(stmt).first()
    if record is None:
        raise LookupError(f"No reanalysis found for project {project_id}.")

    return _serialize_reanalysis(record)
