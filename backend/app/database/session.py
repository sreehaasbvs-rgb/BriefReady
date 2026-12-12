import os
from collections.abc import Generator

from sqlalchemy import Engine, create_engine, event, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from sqlalchemy.pool import NullPool

DEFAULT_DATABASE_URL = "sqlite:///./briefready.db"
VERCEL_SQLITE_URL = "sqlite:////tmp/briefready.db"


def get_database_url() -> str:
    """Return the configured database URL or a writable local/Vercel SQLite path."""
    configured = os.getenv("DATABASE_URL")
    if configured:
        return configured
    if os.getenv("VERCEL"):
        return VERCEL_SQLITE_URL
    return DEFAULT_DATABASE_URL


def create_db_engine(database_url: str | None = None) -> Engine:
    """Create a SQLAlchemy engine with SQLite foreign-key enforcement enabled."""
    url = database_url or get_database_url()
    is_sqlite = url.startswith("sqlite")
    is_file_sqlite = is_sqlite and ":memory:" not in url
    connect_args = {"check_same_thread": False, "timeout": 5} if is_sqlite else {}
    engine_kwargs: dict = {"connect_args": connect_args}
    if is_file_sqlite:
        engine_kwargs["poolclass"] = NullPool
    db_engine = create_engine(url, **engine_kwargs)

    if url.startswith("sqlite"):
        @event.listens_for(db_engine, "connect")
        def _set_sqlite_pragma(dbapi_connection, _connection_record) -> None:
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.execute("PRAGMA busy_timeout=5000")
            if ":memory:" not in url:
                cursor.execute("PRAGMA journal_mode=WAL")
            cursor.close()

    return db_engine


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy ORM models."""


engine = create_db_engine()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def _ensure_sqlite_columns(target_engine: Engine) -> None:
    """Safely add newly introduced columns to existing local SQLite tables."""
    if not str(target_engine.url).startswith("sqlite"):
        return

    migrations: dict[str, list[tuple[str, str]]] = {
        "users": [
            ("preferred_language", "VARCHAR(16) NOT NULL DEFAULT 'en'"),
        ],
        "projects": [
            ("user_id", "INTEGER REFERENCES users(id) ON DELETE SET NULL"),
            ("name", "VARCHAR(200) NOT NULL DEFAULT 'Untitled Project'"),
            ("input_language", "VARCHAR(16) NOT NULL DEFAULT 'auto'"),
            ("output_language", "VARCHAR(16) NOT NULL DEFAULT 'en'"),
        ],
        "requirements": [
            ("source_language", "VARCHAR(32)"),
            ("normalized_text", "TEXT"),
            ("priority", "VARCHAR(20) NOT NULL DEFAULT 'Medium'"),
        ],
        "clarification_questions": [
            ("field_type", "VARCHAR(50) NOT NULL DEFAULT 'Short text'"),
            ("options_json", "TEXT"),
            ("priority", "VARCHAR(20) NOT NULL DEFAULT 'Medium'"),
        ],
        "form_questions": [
            ("priority", "VARCHAR(20) NOT NULL DEFAULT 'Medium'"),
        ],
    }

    added_question_priority = False
    added_form_question_priority = False

    with target_engine.begin() as conn:
        for table_name, columns in migrations.items():
            existing = {
                row[1]
                for row in conn.execute(text(f"PRAGMA table_info({table_name})")).fetchall()
            }
            if not existing:
                continue
            for col_name, col_def in columns:
                if col_name not in existing:
                    conn.execute(
                        text(f"ALTER TABLE {table_name} ADD COLUMN {col_name} {col_def}")
                    )
                    if table_name == "clarification_questions" and col_name == "priority":
                        added_question_priority = True
                    elif table_name == "form_questions" and col_name == "priority":
                        added_form_question_priority = True

        if added_question_priority:
            from app.generation.question_generator import infer_question_priority

            rows = conn.execute(
                text("SELECT id, question_text, reason FROM clarification_questions")
            ).fetchall()
            for q_id, q_text, q_reason in rows:
                inferred = infer_question_priority(q_text or "", q_reason or "")
                conn.execute(
                    text("UPDATE clarification_questions SET priority = :priority WHERE id = :id"),
                    {"priority": inferred, "id": q_id},
                )

        if added_form_question_priority:
            from app.generation.question_generator import PRIORITY_RANK

            conn.execute(
                text(
                    "UPDATE form_questions "
                    "SET priority = COALESCE(("
                    "  SELECT cq.priority FROM clarification_questions cq "
                    "  WHERE cq.id = form_questions.clarification_question_id"
                    "), 'Medium')"
                )
            )
            form_rows = conn.execute(
                text("SELECT id, form_id, priority, display_order FROM form_questions")
            ).fetchall()
            by_form: dict[int, list[tuple[int, str, int]]] = {}
            for fq_id, form_id, priority, disp_order in form_rows:
                by_form.setdefault(form_id, []).append((fq_id, priority or "Medium", disp_order))
            for items in by_form.values():
                items.sort(key=lambda r: (PRIORITY_RANK.get(r[1], 1), r[2], r[0]))
                for new_order, (fq_id, _, _) in enumerate(items, start=1):
                    conn.execute(
                        text("UPDATE form_questions SET display_order = :order WHERE id = :id"),
                        {"order": new_order, "id": fq_id},
                    )


def _migrate_legacy_projects(target_engine: Engine) -> None:
    """Assign pre-ownership legacy projects (user_id IS NULL) to the earliest user."""
    with target_engine.begin() as conn:
        user_tables = {
            row[0]
            for row in conn.execute(
                text("SELECT name FROM sqlite_master WHERE type='table'")
            ).fetchall()
        }
        if "users" not in user_tables or "projects" not in user_tables:
            return

        earliest_user = conn.execute(
            text("SELECT id FROM users ORDER BY created_at ASC, id ASC LIMIT 1")
        ).fetchone()
        if earliest_user is None:
            return

        owner_id = earliest_user[0]
        legacy_rows = conn.execute(
            text("SELECT id, name, original_description FROM projects WHERE user_id IS NULL")
        ).fetchall()

        for proj_id, proj_name, orig_desc in legacy_rows:
            updated_name = proj_name
            if not proj_name or proj_name == "Untitled Project":
                single_line = " ".join((orig_desc or "").strip().split())
                if single_line:
                    updated_name = single_line[:60] + ("..." if len(single_line) > 60 else "")
            conn.execute(
                text(
                    "UPDATE projects SET user_id = :owner_id, name = :name WHERE id = :id"
                ),
                {"owner_id": owner_id, "name": updated_name, "id": proj_id},
            )


def init_db(target_engine: Engine | None = None) -> None:
    """Initialize database tables from registered SQLAlchemy models."""
    import app.models.project  # noqa: F401

    resolved_engine = target_engine or engine
    Base.metadata.create_all(bind=resolved_engine)
    _ensure_sqlite_columns(resolved_engine)
    _migrate_legacy_projects(resolved_engine)


def get_db() -> Generator[Session, None, None]:
    """Provide a transactional database session and ensure it is closed."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
