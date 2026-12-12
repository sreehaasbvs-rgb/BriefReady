import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.api.routes.auth import router as auth_router
from app.api.routes.forms import router as forms_router
from app.api.routes.projects import router as projects_router
from app.api.routes.public_forms import router as public_forms_router
from app.api.routes.questions import router as questions_router
from app.core.security import hash_password
from app.database.session import SessionLocal, init_db
from app.models.project import User

DEFAULT_CORS_ORIGINS = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000"


def _get_cors_origins() -> list[str]:
    raw = os.getenv("CORS_ORIGINS", DEFAULT_CORS_ORIGINS)
    return [origin.strip() for origin in raw.split(",") if origin.strip()]


def ensure_demo_user(session_factory=SessionLocal) -> None:
    """Idempotently seed the Judge / Demo Access user on startup."""
    with session_factory() as db:
        existing = db.scalars(select(User).where(User.email == "demo@briefready.ai")).first()
        if existing is not None:
            return
        demo_user = User(
            full_name="Demo User",
            email="demo@briefready.ai",
            password_hash=hash_password("Demo@1234"),
        )
        try:
            db.add(demo_user)
            db.commit()
        except IntegrityError:
            db.rollback()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Ensure SQLite database tables and default demo account exist on startup."""
    init_db()
    ensure_demo_user()
    yield


app = FastAPI(
    title="BriefReady API",
    lifespan=lifespan,
    telemetry={
        "tracing": False,
        "metrics": False,
        "logs": False
    }
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=_get_cors_origins(),
    allow_origin_regex=r"https://.*\.vercel\.app" if os.getenv("VERCEL") else None,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/api/v1/auth")
app.include_router(projects_router, prefix="/api/v1/projects")
app.include_router(questions_router, prefix="/api/v1/projects")
app.include_router(forms_router, prefix="/api/v1/projects")
app.include_router(public_forms_router, prefix="/api/v1/public/forms")


@app.get("/")
def read_root() -> dict[str, str]:
    return {"message": "BriefReady API is running"}