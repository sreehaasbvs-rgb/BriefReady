from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ProjectAnalysisRequest(BaseModel):
    """Request schema for submitting a project description for analysis."""

    project_name: str | None = Field(
        default=None,
        max_length=200,
        description="Optional project title.",
    )
    description: str = Field(
        ...,
        min_length=1,
        max_length=10000,
        description="Client project description to analyze.",
    )
    input_language: str = Field(
        default="auto",
        min_length=2,
        max_length=16,
        description="Client input language ('auto' for per-message detection or a language code).",
    )
    output_language: str | None = Field(
        default=None,
        min_length=2,
        max_length=16,
        description="Target output language for extracted requirements, questions, and report.",
    )

    @field_validator("description")
    @classmethod
    def description_must_not_be_blank(cls, value: str) -> str:
        """Ensure the project description is not empty or whitespace-only."""
        if not value.strip():
            raise ValueError("Project description must not be empty or whitespace-only.")
        return value


class RequirementResponse(BaseModel):
    """Schema representing a persisted requirement record."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    project_id: int
    requirement_text: str
    category: str
    priority: str = "Medium"
    validation_status: str
    supporting_evidence: str
    validation_reason: str
    source_language: str | None = None
    normalized_text: str | None = None


class RequirementCreateRequest(BaseModel):
    """Request schema for adding a requirement to a project."""

    requirement_text: str = Field(..., min_length=1, max_length=2000)
    category: str = Field(default="Functional", min_length=1, max_length=50)
    priority: Literal["High", "Medium", "Low"] = "Medium"
    validation_status: str = Field(default="Supported", min_length=1, max_length=50)
    supporting_evidence: str | None = Field(default=None, max_length=2000)

    @field_validator("requirement_text")
    @classmethod
    def req_text_must_not_be_blank(cls, value: str) -> str:
        return _validate_non_blank_question(value)

    @field_validator("priority", mode="before")
    @classmethod
    def normalize_req_priority(cls, value: str) -> str:
        return _normalize_priority_input(value) or "Medium"


class RequirementUpdateRequest(BaseModel):
    """Request schema for updating a requirement's text, category, priority, or status."""

    requirement_text: str | None = Field(default=None, min_length=1, max_length=2000)
    category: str | None = Field(default=None, min_length=1, max_length=50)
    priority: Literal["High", "Medium", "Low"] | None = None
    validation_status: str | None = Field(default=None, min_length=1, max_length=50)

    @field_validator("requirement_text")
    @classmethod
    def req_text_optional_not_blank(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return _validate_non_blank_question(value)

    @field_validator("priority", mode="before")
    @classmethod
    def normalize_req_priority(cls, value: str | None) -> str | None:
        return _normalize_priority_input(value)


class RequirementBaselineApproveRequest(BaseModel):
    """Optional payload when approving/signing off a project's requirements baseline."""

    signed_off_by: str | None = Field(default=None, max_length=120)


class PostApprovalImpactResponse(BaseModel):
    """Structured diff of post-approval requirement edits and affected T-01..T-05 tasks."""

    has_baseline: bool = False
    approved_at: str | None = None
    signed_off_by: str | None = None
    has_post_approval_changes: bool = False
    total_changes: int = 0
    diff: dict[str, list[dict[str, Any]]] = Field(
        default_factory=lambda: {"added": [], "modified": [], "removed": []}
    )
    impacted_tasks: list[dict[str, Any]] = Field(default_factory=list)


class RequirementMutationResponse(BaseModel):
    """Response returned after adding or editing a requirement, including task impact."""

    requirement: RequirementResponse
    impact_tracking: PostApprovalImpactResponse
    impacted_tasks: list[dict[str, Any]] = Field(default_factory=list)


class MissingInformationResponse(BaseModel):
    """Schema representing a persisted missing-information record."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    project_id: int
    category: str
    description: str
    reason: str
    suggested_question: str
    supporting_context: str


class ClarificationQuestionResponse(BaseModel):
    """Schema representing a persisted clarification question record."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    project_id: int
    related_requirement_id: int | None
    question_text: str
    reason: str
    field_type: str = "Short text"
    options: list[str] | None = None
    priority: Literal["High", "Medium", "Low"] = "Medium"
    status: str
    created_at: datetime


class ProjectResponse(BaseModel):
    """Schema representing a persisted project record."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    original_description: str
    input_language: str = "auto"
    output_language: str = "en"
    created_at: datetime
    updated_at: datetime


class ProjectSummaryResponse(BaseModel):
    """Summary schema for a user's project dashboard row."""

    id: int
    name: str
    original_description: str
    status: str
    next_route: str
    progress_percent: int
    requirements_count: int
    questions_count: int
    responses_count: int
    has_report: bool
    created_at: datetime
    updated_at: datetime


class ProjectAnalysisDataResponse(BaseModel):
    """Schema representing a project and all its associated analysis data."""

    project: ProjectResponse
    requirements: list[RequirementResponse]
    missing_information: list[MissingInformationResponse]
    clarification_questions: list[ClarificationQuestionResponse]
    impact_tracking: PostApprovalImpactResponse | None = None


def _validate_non_blank_question(value: str) -> str:
    cleaned = value.strip()
    if not cleaned:
        raise ValueError("Question text must not be empty or whitespace-only.")
    return cleaned


def _normalize_priority_input(value: str | None) -> str | None:
    if isinstance(value, str):
        return value.strip().capitalize()
    return value


class QuestionCreateRequest(BaseModel):
    """Request schema for adding a custom clarification question."""

    question_text: str = Field(..., min_length=1, max_length=2000)
    reason: str = Field(default="Added by freelancer", max_length=500)
    related_requirement_id: int | None = None
    field_type: Literal["Short text", "Long text", "Single choice", "Multiple choice", "Yes/No"] | None = None
    options: list[str] | None = None
    priority: Literal["High", "Medium", "Low"] = "Medium"

    @field_validator("question_text")
    @classmethod
    def question_text_must_not_be_blank(cls, value: str) -> str:
        return _validate_non_blank_question(value)

    @field_validator("priority", mode="before")
    @classmethod
    def normalize_priority(cls, value: str) -> str:
        return _normalize_priority_input(value) or "Medium"


class QuestionUpdateRequest(BaseModel):
    """Request schema for editing a clarification question's text and options."""

    question_text: str = Field(..., min_length=1, max_length=2000)
    field_type: Literal["Short text", "Long text", "Single choice", "Multiple choice", "Yes/No"] | None = None
    options: list[str] | None = None
    priority: Literal["High", "Medium", "Low"] | None = None

    @field_validator("question_text")
    @classmethod
    def question_text_must_not_be_blank(cls, value: str) -> str:
        return _validate_non_blank_question(value)

    @field_validator("priority", mode="before")
    @classmethod
    def normalize_priority(cls, value: str | None) -> str | None:
        return _normalize_priority_input(value)


class QuestionPriorityUpdateRequest(BaseModel):
    """Request schema for updating a question's priority."""

    priority: Literal["High", "Medium", "Low"]

    @field_validator("priority", mode="before")
    @classmethod
    def normalize_priority(cls, value: str) -> str:
        return _normalize_priority_input(value) or value


class QuestionStatusUpdateRequest(BaseModel):
    """Request schema for approving, rejecting, or resetting a question status."""

    status: Literal["Pending", "Approved", "Rejected"]

    @field_validator("status", mode="before")
    @classmethod
    def normalize_status(cls, value: str) -> str:
        if isinstance(value, str):
            return value.strip().capitalize()
        return value


class FormGenerateRequest(BaseModel):
    """Optional customization payload when generating a client clarification form."""

    title: str | None = Field(default=None, max_length=200)
    introduction: str | None = Field(default=None, max_length=2000)


class FormQuestionResponse(BaseModel):
    """Schema representing a single question inside a clarification form."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    clarification_question_id: int
    question_text: str
    field_type: str
    options: list[str] | None = None
    priority: str = "Medium"
    display_order: int


class ClarificationFormResponse(BaseModel):
    """Schema representing a generated client clarification form."""

    form_id: int
    project_id: int
    project_description: str
    title: str
    introduction: str
    status: str
    created_at: datetime
    questions: list[FormQuestionResponse]


class ShareableLinkRequest(BaseModel):
    """Optional configuration when generating a shareable form link."""

    expires_in_days: int | None = Field(default=None, gt=0, le=365)


class ShareableLinkResponse(BaseModel):
    """Schema representing a shareable public link for a clarification form."""

    form_id: int
    project_id: int
    public_token: str
    public_url: str
    is_link_active: bool
    link_created_at: datetime
    link_expires_at: datetime | None


class PublicFormQuestionResponse(BaseModel):
    """Publicly safe schema for a form question without internal database IDs."""

    question_id: int
    question_text: str
    field_type: str
    options: list[str] | None = None
    priority: str = "Medium"
    display_order: int


class PublicClarificationFormResponse(BaseModel):
    """Publicly safe schema for client-facing clarification form access."""

    title: str
    introduction: str
    questions: list[PublicFormQuestionResponse]


class AnswerSubmissionItem(BaseModel):
    """Single answer submitted by a client for a form question."""

    question_id: int = Field(..., gt=0)
    answer: str | bool | list[str]
    other_text: str | None = Field(default=None, max_length=1000)
    additional_details: str | None = Field(default=None, max_length=2000)


class PublicFormSubmissionRequest(BaseModel):
    """Payload for submitting client answers to a public clarification form."""

    answers: list[AnswerSubmissionItem] = Field(..., min_length=1)


class PublicFormSubmissionResponse(BaseModel):
    """Confirmation returned after a client submits form responses."""

    message: str
    submitted_count: int
    submitted_at: datetime


class ClientResponseItemResponse(BaseModel):
    """Freelancer-facing schema for an individual submitted client response."""

    id: int
    form_id: int
    question_id: int
    question_text: str
    field_type: str
    answer: str
    submitted_at: datetime


class ProjectResponsesSummaryResponse(BaseModel):
    """Freelancer-facing schema containing all client responses for a project form."""

    project_id: int
    form_id: int
    form_title: str
    total_responses: int
    responses: list[ClientResponseItemResponse]


class ProjectAnalysisPipelineResponse(BaseModel):
    """Complete structured response returned by the initial project analysis pipeline."""

    project_id: int
    project_name: str
    original_description: str
    cleaned_description: str
    extracted_requirements: list[dict[str, Any]]
    requirement_classifications: list[dict[str, Any]]
    validation_results: list[dict[str, Any]]
    missing_information: list[MissingInformationResponse]
    clarification_questions: list[ClarificationQuestionResponse]
    analysis_status: str
    input_language: str = "auto"
    output_language: str = "en"


class PostClarificationReanalysisResponse(BaseModel):
    """Structured response returned after post-clarification reanalysis."""

    reanalysis_id: int
    project_id: int
    reanalysis_status: str
    updated_requirements: list[dict[str, Any]]
    newly_confirmed_requirements: list[dict[str, Any]]
    resolved_missing_information: list[dict[str, Any]]
    remaining_missing_information: list[dict[str, Any]]
    updated_clarification_questions: list[dict[str, Any]]
    client_response_references: list[dict[str, Any]]
    ai_recommendations: list[dict[str, Any]]
    created_at: datetime


class ReportGenerateRequest(BaseModel):
    """Optional configuration when generating a final project execution report."""

    project_name: str | None = Field(default=None, max_length=200)
    regenerate: bool = False
    output_language: str | None = Field(default=None, min_length=2, max_length=16)


class ProjectLanguageUpdateRequest(BaseModel):
    """Request schema for updating a project's independent input/output languages."""

    input_language: str | None = Field(default=None, min_length=2, max_length=16)
    output_language: str | None = Field(default=None, min_length=2, max_length=16)


class ExecutionReportSections(BaseModel):
    """Developer-focused 9-section final project execution specification."""

    project_overview: dict[str, Any]
    features_to_implement: list[dict[str, Any]]
    functional_requirements: list[dict[str, Any]]
    ui_and_design_requirements: list[dict[str, Any]]
    technical_requirements: dict[str, Any]
    deliverables: list[dict[str, Any]]
    development_tasks: list[dict[str, Any]]
    dependencies_and_constraints: list[dict[str, Any]]
    unresolved_decisions: dict[str, Any]
    ai_recommendations: list[dict[str, Any]]
    implementation_checklist: list[dict[str, Any]]


class ExecutionReportResponse(BaseModel):
    """Persisted final project execution report returned by the API."""

    report_id: int
    project_id: int
    reanalysis_id: int | None
    report_status: str
    version: int
    output_language: str = "en"
    created_at: datetime
    updated_at: datetime
    report: ExecutionReportSections
    impact_tracking: PostApprovalImpactResponse | None = None
    impacted_tasks: list[dict[str, Any]] = Field(default_factory=list)


class UserSignupRequest(BaseModel):
    """Request schema for registering a new freelancer account."""

    full_name: str = Field(..., min_length=2, max_length=120)
    email: str = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=8, max_length=128)
    preferred_language: str = Field(default="en", min_length=2, max_length=16)

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Full name must be at least 2 characters.")
        return cleaned

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        cleaned = value.strip().lower()
        if "@" not in cleaned or "." not in cleaned.split("@")[-1]:
            raise ValueError("Please enter a valid email address.")
        return cleaned


class UserLoginRequest(BaseModel):
    """Request schema for authenticating an existing freelancer."""

    email: str = Field(..., min_length=5, max_length=255)
    password: str = Field(..., min_length=1, max_length=128)
    remember_me: bool = False
    preferred_language: str | None = Field(default=None, min_length=2, max_length=16)

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.strip().lower()


class UserResponse(BaseModel):
    """Publicly safe freelancer profile schema."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: str
    preferred_language: str = "en"
    created_at: datetime


class AuthTokenResponse(BaseModel):
    """Response returned on successful signup or login."""

    access_token: str
    token_type: str = "bearer"
    expires_at: datetime
    user: UserResponse


class UserProfileUpdateRequest(BaseModel):
    """Request schema for updating freelancer profile details."""

    full_name: str | None = Field(default=None, min_length=2, max_length=120)
    preferred_language: str | None = Field(default=None, min_length=2, max_length=16)

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Full name must be at least 2 characters.")
        return cleaned
