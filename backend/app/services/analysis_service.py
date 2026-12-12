import json
from typing import Any

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.classification.classifier import classify_requirements
from app.database.repository import _normalize_question_status
from app.extraction.extractor import extract_requirements
from app.extraction.missing_info import detect_missing_information
from app.generation.question_generator import (
    generate_clarification_questions,
    normalize_question_priority,
)
from app.models.project import (
    ClarificationQuestion,
    MissingInformation,
    Project,
    Requirement,
)
from app.nlp.localization import (
    localize_question_text,
    localize_requirement_statement,
    localize_validation_reason,
    normalize_lang_code,
)
from app.nlp.preprocessing import preprocess_description
from app.schemas.project import (
    ClarificationQuestionResponse,
    MissingInformationResponse,
    ProjectAnalysisPipelineResponse,
)
from app.validation.validator import validate_requirements


def run_initial_analysis(
    db: Session,
    description: str,
    user_id: int | None = None,
    project_name: str | None = None,
    lang: str = "en",
    input_language: str = "auto",
) -> ProjectAnalysisPipelineResponse:
    """Execute the full initial NLP analysis pipeline and persist results atomically."""
    if not isinstance(description, str) or not description.strip():
        raise ValueError("Project description must not be empty or whitespace-only.")

    # 1. Run existing NLP & rule-based pipeline modules
    preprocessed = preprocess_description(description)
    extracted = extract_requirements(preprocessed)
    classified = classify_requirements(extracted)
    validated = validate_requirements(description, classified)
    missing_info = detect_missing_information(description, extracted, classified)
    generated_questions = generate_clarification_questions(
        classified=classified,
        validated=validated,
        missing_info=missing_info,
    )

    # 2. Persist project and all analysis outputs in a single atomic transaction
    try:
        cleaned_name = (project_name or "").strip()
        if not cleaned_name:
            single_line = " ".join(description.strip().split())
            cleaned_name = single_line[:60] + ("..." if len(single_line) > 60 else "")

        target_lang = normalize_lang_code(lang)
        norm_input_lang = (
            "auto"
            if not input_language or input_language.strip().lower() == "auto"
            else normalize_lang_code(input_language)
        )
        project = Project(
            name=cleaned_name,
            original_description=description,
            user_id=user_id,
            input_language=norm_input_lang,
            output_language=target_lang,
        )
        db.add(project)
        db.flush()

        extracted_lang_by_stmt = {
            str(r.get("statement") or "").strip(): str(r.get("language") or "en")
            for r in (extracted.get("requirements") or [])
        }
        seen_req_texts: set[str] = set()
        req_id_map: dict[str, int] = {}
        saved_requirements: list[tuple[str, Requirement]] = []

        for item in validated.get("validated_requirements") or []:
            raw_stmt = str(item.get("statement") or "").strip()
            if not raw_stmt or raw_stmt.lower() in seen_req_texts:
                continue
            seen_req_texts.add(raw_stmt.lower())

            source_lang = extracted_lang_by_stmt.get(
                raw_stmt,
                "en" if norm_input_lang == "auto" else norm_input_lang,
            )
            display_stmt = localize_requirement_statement(raw_stmt, target_lang)
            reason_text = localize_validation_reason(
                str(item.get("explanation") or ""), target_lang
            )

            req_record = Requirement(
                project_id=project.id,
                requirement_text=display_stmt,
                category=str(item.get("category") or "Unclear"),
                validation_status=str(item.get("status") or "Needs Review"),
                supporting_evidence=str(item.get("source_sentence") or ""),
                validation_reason=reason_text,
                source_language=source_lang,
                normalized_text=raw_stmt,
            )
            db.add(req_record)
            saved_requirements.append((str(item.get("id") or ""), req_record))

        db.flush()
        for pipeline_req_id, req_record in saved_requirements:
            if pipeline_req_id:
                req_id_map[pipeline_req_id] = req_record.id

        seen_missing: set[tuple[str, str]] = set()
        saved_missing: list[MissingInformation] = []
        for item in missing_info.get("missing_information") or []:
            category = str(item.get("category") or "").strip()
            item_desc = str(item.get("item") or "").strip()
            if not category or not item_desc:
                continue
            key = (category.lower(), item_desc.lower())
            if key in seen_missing:
                continue
            seen_missing.add(key)

            missing_record = MissingInformation(
                project_id=project.id,
                category=category,
                description=item_desc,
                reason=str(item.get("reason") or ""),
                suggested_question=str(item.get("suggested_question") or ""),
                supporting_context=str(item.get("supporting_context") or ""),
            )
            db.add(missing_record)
            saved_missing.append(missing_record)

        seen_questions: set[str] = set()
        saved_questions: list[ClarificationQuestion] = []
        for item in generated_questions.get("questions") or []:
            q_text = str(item.get("question") or "").strip()
            if not q_text or q_text.lower() in seen_questions:
                continue
            seen_questions.add(q_text.lower())
            localized_q = localize_question_text(q_text, target_lang)

            raw_rel = item.get("related_requirement_id")
            resolved_req_id = (
                req_id_map.get(raw_rel) if isinstance(raw_rel, str) else None
            )
            options = item.get("options")
            options_json = json.dumps(options) if isinstance(options, list) and options else None
            q_record = ClarificationQuestion(
                project_id=project.id,
                related_requirement_id=resolved_req_id,
                question_text=localized_q,
                reason=str(item.get("reason") or ""),
                field_type=str(item.get("field_type") or "Short text"),
                options_json=options_json,
                priority=normalize_question_priority(item.get("priority")),
                status=_normalize_question_status(str(item.get("status") or "Pending")),
            )
            db.add(q_record)
            saved_questions.append(q_record)

        db.commit()
        db.refresh(project)
        for m in saved_missing:
            db.refresh(m)
        for q in saved_questions:
            db.refresh(q)
    except SQLAlchemyError as exc:
        db.rollback()
        raise RuntimeError("Failed to persist project analysis.") from exc
    except Exception as exc:
        db.rollback()
        raise RuntimeError("Unexpected error during project analysis persistence.") from exc

    return ProjectAnalysisPipelineResponse(
        project_id=project.id,
        project_name=project.name,
        original_description=description,
        cleaned_description=preprocessed.get("cleaned_text", ""),
        extracted_requirements=list(extracted.get("requirements") or []),
        requirement_classifications=list(classified.get("classified_requirements") or []),
        validation_results=list(validated.get("validated_requirements") or []),
        missing_information=[
            MissingInformationResponse.model_validate(m) for m in saved_missing
        ],
        clarification_questions=[
            ClarificationQuestionResponse.model_validate(q) for q in saved_questions
        ],
        analysis_status="completed",
        input_language=project.input_language,
        output_language=project.output_language,
    )
