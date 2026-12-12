from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.security import get_current_user, verify_project_ownership
from app.database.repository import (
    delete_project,
    get_project_analysis_data,
    list_user_projects,
)
from app.database.session import get_db
from app.models.project import User
from app.schemas.project import (
    ExecutionReportResponse,
    PostClarificationReanalysisResponse,
    ProjectAnalysisDataResponse,
    ProjectAnalysisPipelineResponse,
    ProjectAnalysisRequest,
    ProjectLanguageUpdateRequest,
    ProjectResponse,
    ProjectSummaryResponse,
    ReportGenerateRequest,
)
from app.models.project import Project
from app.nlp.localization import normalize_lang_code
from app.services.analysis_service import run_initial_analysis
from app.services.reanalysis_service import (
    get_latest_reanalysis,
    run_post_clarification_reanalysis,
)
from app.services.report_service import generate_execution_report, get_project_report

router = APIRouter(tags=["projects"], dependencies=[Depends(get_current_user)])


@router.get("", response_model=list[ProjectSummaryResponse])
def list_my_projects(
    search: str | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    sort_by: str = Query(default="updated_at"),
    order: str = Query(default="desc"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ProjectSummaryResponse]:
    """List all projects belonging to the authenticated user."""
    items = list_user_projects(
        db=db,
        user_id=current_user.id,
        search=search,
        status=status_filter,
        sort_by=sort_by,
        order=order,
    )
    return [ProjectSummaryResponse.model_validate(item) for item in items]


@router.post("/analyze", response_model=ProjectAnalysisPipelineResponse)
def analyze_project(
    request: ProjectAnalysisRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProjectAnalysisPipelineResponse:
    """Run the initial NLP analysis pipeline and persist results for a project."""
    try:
        return run_initial_analysis(
            db=db,
            description=request.description,
            user_id=current_user.id,
            project_name=request.project_name,
            lang=request.output_language or getattr(current_user, "preferred_language", "en"),
            input_language=request.input_language,
        )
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


@router.get("/{project_id}", response_model=ProjectAnalysisDataResponse)
def retrieve_project_analysis(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProjectAnalysisDataResponse:
    """Retrieve a persisted project and all of its associated analysis data."""
    verify_project_ownership(db, project_id, current_user)
    data = get_project_analysis_data(db=db, project_id=project_id)
    if data is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Project with ID {project_id} was not found.",
        )
    return ProjectAnalysisDataResponse.model_validate(data)


@router.patch("/{project_id}/languages", response_model=ProjectResponse)
def update_project_languages(
    project_id: int,
    payload: ProjectLanguageUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProjectResponse:
    """Update a project's independent input and output language settings."""
    project: Project = verify_project_ownership(db, project_id, current_user)
    if payload.input_language is not None:
        raw_in = payload.input_language.strip().lower()
        project.input_language = "auto" if raw_in == "auto" else normalize_lang_code(raw_in)
    if payload.output_language is not None:
        project.output_language = normalize_lang_code(payload.output_language)
    db.commit()
    db.refresh(project)
    return ProjectResponse.model_validate(project)


@router.delete("/{project_id}", response_model=dict[str, str])
def remove_project(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Delete a project owned by the authenticated user."""
    verify_project_ownership(db, project_id, current_user)
    delete_project(db=db, project_id=project_id)
    return {"message": "Project deleted successfully"}


@router.post(
    "/{project_id}/reanalyze",
    response_model=PostClarificationReanalysisResponse,
)
def reanalyze_project(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PostClarificationReanalysisResponse:
    """Trigger post-clarification reanalysis using submitted client responses."""
    verify_project_ownership(db, project_id, current_user)
    try:
        return run_post_clarification_reanalysis(db=db, project_id=project_id)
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


@router.get(
    "/{project_id}/reanalysis",
    response_model=PostClarificationReanalysisResponse,
)
def retrieve_project_reanalysis(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PostClarificationReanalysisResponse:
    """Retrieve the latest persisted post-clarification reanalysis for a project."""
    verify_project_ownership(db, project_id, current_user)
    try:
        return get_latest_reanalysis(db=db, project_id=project_id)
    except LookupError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


@router.post(
    "/{project_id}/report",
    response_model=ExecutionReportResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_project_report(
    project_id: int,
    payload: ReportGenerateRequest | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ExecutionReportResponse:
    """Generate or update the final project execution report."""
    verify_project_ownership(db, project_id, current_user)
    try:
        return generate_execution_report(
            db=db,
            project_id=project_id,
            project_name=payload.project_name if payload else None,
            regenerate=payload.regenerate if payload else False,
            lang=(
                payload.output_language
                if payload and payload.output_language
                else None
            ),
        )
    except LookupError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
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


@router.get(
    "/{project_id}/report",
    response_model=ExecutionReportResponse,
)
def retrieve_project_report(
    project_id: int,
    lang: str | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ExecutionReportResponse:
    """Retrieve the persisted final execution report for a project."""
    verify_project_ownership(db, project_id, current_user)
    try:
        return get_project_report(db=db, project_id=project_id, lang=lang)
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


@router.get(
    "/{project_id}/reanalysis",
    response_model=PostClarificationReanalysisResponse,
)
def retrieve_project_reanalysis(
    project_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PostClarificationReanalysisResponse:
    """Retrieve the latest persisted post-clarification reanalysis for a project."""
    verify_project_ownership(db, project_id, current_user)
    try:
        return get_latest_reanalysis(db=db, project_id=project_id)
    except LookupError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc


@router.post(
    "/{project_id}/report",
    response_model=ExecutionReportResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_project_report(
    project_id: int,
    payload: ReportGenerateRequest | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ExecutionReportResponse:
    """Generate or update the final project execution report."""
    verify_project_ownership(db, project_id, current_user)
    try:
        return generate_execution_report(
            db=db,
            project_id=project_id,
            project_name=payload.project_name if payload else None,
            regenerate=payload.regenerate if payload else False,
            lang=(
                payload.output_language
                if payload and payload.output_language
                else None
            ),
        )
    except LookupError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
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


@router.get(
    "/{project_id}/report",
    response_model=ExecutionReportResponse,
)
def retrieve_project_report(
    project_id: int,
    lang: str | None = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ExecutionReportResponse:
    """Retrieve the persisted final execution report for a project."""
    verify_project_ownership(db, project_id, current_user)
    try:
        return get_project_report(db=db, project_id=project_id, lang=lang)
    except LookupError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc
