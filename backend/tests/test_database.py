from pathlib import Path

import pytest
from sqlalchemy import inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, sessionmaker

from app.classification.classifier import classify_requirements
from app.database.repository import (
    create_project,
    get_project_analysis_data,
    get_project_by_id,
    save_clarification_questions,
    save_missing_information,
    save_requirements,
)
from app.database.session import create_db_engine, init_db
from app.extraction.extractor import extract_requirements
from app.extraction.missing_info import detect_missing_information
from app.generation.question_generator import generate_clarification_questions
from app.models.project import ClarificationQuestion, MissingInformation, Requirement
from app.nlp.preprocessing import preprocess_description
from app.schemas.project import ProjectAnalysisDataResponse
from app.validation.validator import validate_requirements


@pytest.fixture()
def temp_db_session_factory(tmp_path: Path) -> sessionmaker[Session]:
    """Create an isolated temporary SQLite database for each test."""
    db_file = tmp_path / "test_briefready.db"
    test_engine = create_db_engine(f"sqlite:///{db_file}")
    init_db(target_engine=test_engine)
    factory = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
    try:
        yield factory
    finally:
        test_engine.dispose()


def test_database_initialization(tmp_path: Path) -> None:
    db_file = tmp_path / "init_test.db"
    test_engine = create_db_engine(f"sqlite:///{db_file}")
    init_db(target_engine=test_engine)

    table_names = set(inspect(test_engine).get_table_names())
    test_engine.dispose()

    assert {
        "projects",
        "requirements",
        "missing_information",
        "clarification_questions",
    }.issubset(table_names)


def test_create_and_retrieve_project(temp_db_session_factory: sessionmaker[Session]) -> None:
    with temp_db_session_factory() as db:
        project = create_project(db, "Build a web app for booking fitness classes.")
        assert project.id is not None
        assert project.created_at is not None
        assert project.updated_at is not None

        fetched = get_project_by_id(db, project.id)
        assert fetched is not None
        assert fetched.id == project.id
        assert fetched.original_description == "Build a web app for booking fitness classes."


def test_save_requirements_and_avoid_duplicates(
    temp_db_session_factory: sessionmaker[Session],
) -> None:
    description = "Users must log in with email."
    validated = validate_requirements(
        description,
        classify_requirements(extract_requirements(preprocess_description(description))),
    )

    with temp_db_session_factory() as db:
        project = create_project(db, description)
        saved_first = save_requirements(db, project.id, validated["validated_requirements"])
        saved_second = save_requirements(db, project.id, validated["validated_requirements"])

        assert len(saved_first) == 1
        assert len(saved_second) == 0
        assert saved_first[0].requirement_text == "Users must log in with email."
        assert saved_first[0].category == "Functional"
        assert saved_first[0].validation_status == "Supported"
        assert saved_first[0].supporting_evidence == "Users must log in with email."


def test_save_missing_information_and_clarification_questions(
    temp_db_session_factory: sessionmaker[Session],
) -> None:
    description = "Build an e-commerce store. Make it modern and nice."
    extracted = extract_requirements(preprocess_description(description))
    classified = classify_requirements(extracted)
    validated = validate_requirements(description, classified)
    missing = detect_missing_information(description, extracted, classified)
    questions = generate_clarification_questions(classified, validated, missing)

    with temp_db_session_factory() as db:
        project = create_project(db, description)
        saved_reqs = save_requirements(db, project.id, validated["validated_requirements"])
        req_id_map = {
            orig["id"]: db_req.id
            for orig, db_req in zip(validated["validated_requirements"], saved_reqs)
        }

        saved_missing = save_missing_information(
            db, project.id, missing["missing_information"]
        )
        saved_questions = save_clarification_questions(
            db,
            project.id,
            questions["questions"],
            requirement_id_map=req_id_map,
        )

        assert len(saved_missing) == len(missing["missing_information"])
        assert len(saved_questions) == len(questions["questions"])
        linked_questions = [q for q in saved_questions if q.related_requirement_id is not None]
        assert len(linked_questions) >= 1


def test_retrieve_related_project_data_and_persistence(
    temp_db_session_factory: sessionmaker[Session],
) -> None:
    description = "Build an e-commerce store. Make it modern and nice."
    extracted = extract_requirements(preprocess_description(description))
    classified = classify_requirements(extracted)
    validated = validate_requirements(description, classified)
    missing = detect_missing_information(description, extracted, classified)
    questions = generate_clarification_questions(classified, validated, missing)

    with temp_db_session_factory() as db:
        project = create_project(db, description)
        project_id = project.id
        saved_reqs = save_requirements(db, project_id, validated["validated_requirements"])
        req_id_map = {
            orig["id"]: db_req.id
            for orig, db_req in zip(validated["validated_requirements"], saved_reqs)
        }
        save_missing_information(db, project_id, missing["missing_information"])
        save_clarification_questions(
            db, project_id, questions["questions"], requirement_id_map=req_id_map
        )

    # Open a brand-new session to verify SQLite persistence across sessions
    with temp_db_session_factory() as new_db:
        analysis_data = get_project_analysis_data(new_db, project_id)
        assert analysis_data is not None

        validated_schema = ProjectAnalysisDataResponse.model_validate(analysis_data)
        assert validated_schema.project.id == project_id
        assert len(validated_schema.requirements) == len(validated["validated_requirements"])
        assert len(validated_schema.missing_information) == len(missing["missing_information"])
        assert len(validated_schema.clarification_questions) == len(questions["questions"])


def test_foreign_key_constraints_enforced(
    temp_db_session_factory: sessionmaker[Session],
) -> None:
    with temp_db_session_factory() as db:
        orphan_req = Requirement(
            project_id=99999,
            requirement_text="Orphan requirement",
            category="Functional",
            validation_status="Supported",
            supporting_evidence="Evidence",
            validation_reason="Reason",
        )
        db.add(orphan_req)
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()

        orphan_missing = MissingInformation(
            project_id=99999,
            category="Security",
            description="Missing security",
            reason="Reason",
            suggested_question="What security is needed?",
            supporting_context="Context",
        )
        db.add(orphan_missing)
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()

        orphan_question = ClarificationQuestion(
            project_id=99999,
            related_requirement_id=None,
            question_text="Clarify?",
            reason="Reason",
            status="pending",
        )
        db.add(orphan_question)
        with pytest.raises(IntegrityError):
            db.commit()
        db.rollback()


def test_invalid_project_ids_handled_safely(
    temp_db_session_factory: sessionmaker[Session],
) -> None:
    with temp_db_session_factory() as db:
        assert get_project_by_id(db, 9999) is None
        assert get_project_by_id(db, -1) is None
        assert get_project_analysis_data(db, 9999) is None
        assert get_project_analysis_data(db, 0) is None

        with pytest.raises(ValueError):
            save_requirements(db, 9999, [])
        with pytest.raises(ValueError):
            save_missing_information(db, 9999, [])
        with pytest.raises(ValueError):
            save_clarification_questions(db, 9999, [])
