import os
from collections.abc import Generator

from sqlalchemy import Engine, create_engine, event, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from sqlalchemy.pool import NullPool

DEFAULT_DATABASE_URL = "sqlite:///./briefready.db"


def get_database_url() -> str:
    """Return the configured database URL or the default local SQLite path."""
    return os.getenv("DATABASE_URL", DEFAULT_DATABASE_URL)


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
        "projects": [
            ("user_id", "INTEGER REFERENCES users(id) ON DELETE SET NULL"),
            ("name", "VARCHAR(200) NOT NULL DEFAULT 'Untitled Project'"),
        ],
        "clarification_questions": [
            ("field_type", "VARCHAR(50) NOT NULL DEFAULT 'Short text'"),
            ("options_json", "TEXT"),
        ],
    }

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
