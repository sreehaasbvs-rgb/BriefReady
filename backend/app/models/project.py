import json
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    """ORM model representing a registered freelancer account."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    preferred_language: Mapped[str] = mapped_column(String(16), nullable=False, default="en")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utc_now
    )

    projects: Mapped[list["Project"]] = relationship(back_populates="owner")
    sessions: Mapped[list["UserSession"]] = relationship(
        back_populates="user", cascade="all, delete-orphan"
    )


class UserSession(Base):
    """ORM model storing active freelancer authentication sessions."""

    __tablename__ = "user_sessions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    token: Mapped[str] = mapped_column(String(128), unique=True, nullable=False, index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utc_now
    )
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    user: Mapped["User"] = relationship(back_populates="sessions")


class Project(Base):
    """ORM model representing a client project description submission."""

    __tablename__ = "projects"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    name: Mapped[str] = mapped_column(
        String(200), nullable=False, default="Untitled Project"
    )
    original_description: Mapped[str] = mapped_column(Text, nullable=False)
    input_language: Mapped[str] = mapped_column(String(16), nullable=False, default="auto")
    output_language: Mapped[str] = mapped_column(String(16), nullable=False, default="en")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utc_now
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utc_now, onupdate=_utc_now
    )

    owner: Mapped["User | None"] = relationship(back_populates="projects")

    requirements: Mapped[list["Requirement"]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
    )
    missing_information: Mapped[list["MissingInformation"]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
    )
    clarification_questions: Mapped[list["ClarificationQuestion"]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
    )
    clarification_forms: Mapped[list["ClarificationForm"]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
    )
    reanalysis_results: Mapped[list["ReanalysisResult"]] = relationship(
        back_populates="project",
        cascade="all, delete-orphan",
    )
    execution_report: Mapped["ExecutionReport | None"] = relationship(
        back_populates="project",
        uselist=False,
        cascade="all, delete-orphan",
    )
    requirement_baseline: Mapped["RequirementBaseline | None"] = relationship(
        back_populates="project",
        uselist=False,
        cascade="all, delete-orphan",
    )


class Requirement(Base):
    """ORM model representing an extracted, classified, and validated requirement."""

    __tablename__ = "requirements"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    project_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    requirement_text: Mapped[str] = mapped_column(Text, nullable=False)
    category: Mapped[str] = mapped_column(String(50), nullable=False)
    priority: Mapped[str] = mapped_column(String(20), nullable=False, default="Medium")
    validation_status: Mapped[str] = mapped_column(String(50), nullable=False)
    supporting_evidence: Mapped[str] = mapped_column(Text, nullable=False)
    validation_reason: Mapped[str] = mapped_column(Text, nullable=False)
    source_language: Mapped[str | None] = mapped_column(String(32), nullable=True)
    normalized_text: Mapped[str | None] = mapped_column(Text, nullable=True)

    project: Mapped["Project"] = relationship(back_populates="requirements")
    clarification_questions: Mapped[list["ClarificationQuestion"]] = relationship(
        back_populates="related_requirement"
    )


class MissingInformation(Base):
    """ORM model representing a detected missing project detail."""

    __tablename__ = "missing_information"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    project_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    category: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    suggested_question: Mapped[str] = mapped_column(Text, nullable=False)
    supporting_context: Mapped[str] = mapped_column(Text, nullable=False)

    project: Mapped["Project"] = relationship(back_populates="missing_information")


class ClarificationQuestion(Base):
    """ORM model representing a clarification question for a project."""

    __tablename__ = "clarification_questions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    project_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    related_requirement_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("requirements.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    question_text: Mapped[str] = mapped_column(Text, nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    field_type: Mapped[str] = mapped_column(
        String(50), nullable=False, default="Short text"
    )
    options_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    priority: Mapped[str] = mapped_column(String(20), nullable=False, default="Medium")
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="pending")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utc_now
    )

    project: Mapped["Project"] = relationship(back_populates="clarification_questions")
    related_requirement: Mapped["Requirement | None"] = relationship(
        back_populates="clarification_questions"
    )

    @property
    def options(self) -> list[str] | None:
        if not self.options_json:
            return None
        return json.loads(self.options_json)


class ClarificationForm(Base):
    """ORM model representing a generated client-facing clarification form."""

    __tablename__ = "clarification_forms"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    project_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    introduction: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="active")
    public_token: Mapped[str | None] = mapped_column(
        String(64), unique=True, nullable=True, index=True
    )
    link_created_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    link_expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    is_link_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utc_now
    )

    project: Mapped["Project"] = relationship(back_populates="clarification_forms")
    form_questions: Mapped[list["FormQuestion"]] = relationship(
        back_populates="form",
        cascade="all, delete-orphan",
        order_by="FormQuestion.display_order",
    )
    responses: Mapped[list["ClientResponse"]] = relationship(
        back_populates="form",
        cascade="all, delete-orphan",
    )


class FormQuestion(Base):
    """ORM model linking an approved clarification question to a form with its field type."""

    __tablename__ = "form_questions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    form_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("clarification_forms.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    clarification_question_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("clarification_questions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    question_text: Mapped[str] = mapped_column(Text, nullable=False)
    field_type: Mapped[str] = mapped_column(String(50), nullable=False)
    options_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    priority: Mapped[str] = mapped_column(String(20), nullable=False, default="Medium")
    display_order: Mapped[int] = mapped_column(Integer, nullable=False)

    form: Mapped["ClarificationForm"] = relationship(back_populates="form_questions")
    clarification_question: Mapped["ClarificationQuestion"] = relationship()
    responses: Mapped[list["ClientResponse"]] = relationship(
        back_populates="question",
        cascade="all, delete-orphan",
    )

    @property
    def options(self) -> list[str] | None:
        if not self.options_json:
            return None
        return json.loads(self.options_json)


class ClientResponse(Base):
    """ORM model storing a client's answer to a specific clarification form question."""

    __tablename__ = "client_responses"
    __table_args__ = (
        UniqueConstraint("form_id", "question_id", name="uq_form_question_response"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    form_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("clarification_forms.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    question_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("form_questions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    answer: Mapped[str] = mapped_column(Text, nullable=False)
    submitted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utc_now
    )

    form: Mapped["ClarificationForm"] = relationship(back_populates="responses")
    question: Mapped["FormQuestion"] = relationship(back_populates="responses")


class ReanalysisResult(Base):
    """ORM model storing a post-clarification reanalysis snapshot without overwriting history."""

    __tablename__ = "reanalysis_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    project_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    form_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("clarification_forms.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    reanalysis_status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="completed"
    )
    updated_requirements_json: Mapped[str] = mapped_column(Text, nullable=False)
    newly_confirmed_requirements_json: Mapped[str] = mapped_column(Text, nullable=False)
    resolved_missing_information_json: Mapped[str] = mapped_column(Text, nullable=False)
    remaining_missing_information_json: Mapped[str] = mapped_column(Text, nullable=False)
    updated_clarification_questions_json: Mapped[str] = mapped_column(Text, nullable=False)
    client_response_references_json: Mapped[str] = mapped_column(Text, nullable=False)
    ai_recommendations_json: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utc_now
    )

    project: Mapped["Project"] = relationship(back_populates="reanalysis_results")


class ExecutionReport(Base):
    """ORM model storing the final structured project execution report."""

    __tablename__ = "execution_reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    project_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    reanalysis_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("reanalysis_results.id", ondelete="SET NULL"),
        nullable=True,
    )
    report_status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="generated"
    )
    report_json: Mapped[str] = mapped_column(Text, nullable=False)
    version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utc_now
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utc_now, onupdate=_utc_now
    )

    project: Mapped["Project"] = relationship(back_populates="execution_report")


class RequirementBaseline(Base):
    """ORM model storing the approved/signed-off requirement baseline snapshot for impact tracking."""

    __tablename__ = "requirement_baselines"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    project_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    signed_off_by: Mapped[str | None] = mapped_column(String(120), nullable=True)
    snapshot_json: Mapped[str] = mapped_column(Text, nullable=False)
    approved_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utc_now
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_utc_now, onupdate=_utc_now
    )

    project: Mapped["Project"] = relationship(back_populates="requirement_baseline")
