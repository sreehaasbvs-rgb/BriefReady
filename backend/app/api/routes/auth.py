import logging
import time

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import (
    create_user_session,
    get_current_user,
    hash_password,
    verify_password,
)
from app.database.session import get_db
from app.models.project import Project, User, UserSession
from app.schemas.project import (
    AuthTokenResponse,
    UserLoginRequest,
    UserProfileUpdateRequest,
    UserResponse,
    UserSignupRequest,
)

router = APIRouter(tags=["auth"])
logger = logging.getLogger("uvicorn.error")
_bearer = HTTPBearer(auto_error=False)


@router.post(
    "/signup",
    response_model=AuthTokenResponse,
    status_code=status.HTTP_201_CREATED,
)
def signup(
    payload: UserSignupRequest,
    db: Session = Depends(get_db),
) -> AuthTokenResponse:
    """Register a new freelancer account and issue a session token."""
    existing = db.scalars(select(User).where(User.email == payload.email)).first()
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    user = User(
        full_name=payload.full_name,
        email=payload.email,
        password_hash=hash_password(payload.password),
        preferred_language=(payload.preferred_language or "en").strip().lower() or "en",
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    # If this is the very first user on a legacy database, claim unowned pre-auth projects.
    total_users = db.scalar(select(func.count(User.id))) or 0
    if total_users == 1:
        legacy_projects = list(
            db.scalars(select(Project).where(Project.user_id.is_(None))).all()
        )
        for proj in legacy_projects:
            proj.user_id = user.id
            if not proj.name or proj.name == "Untitled Project":
                single_line = " ".join(proj.original_description.strip().split())
                proj.name = single_line[:60] + ("..." if len(single_line) > 60 else "")
        if legacy_projects:
            db.commit()

    session = create_user_session(db, user.id, remember_me=False)
    return AuthTokenResponse(
        access_token=session.token,
        expires_at=session.expires_at,
        user=UserResponse.model_validate(user),
    )


@router.post("/login", response_model=AuthTokenResponse)
def login(
    payload: UserLoginRequest,
    db: Session = Depends(get_db),
) -> AuthTokenResponse:
    """Authenticate an existing freelancer and issue a session token."""
    t0 = time.perf_counter()
    logger.info("[auth.login] 1. Request received for email=%s", payload.email)

    user = db.scalars(select(User).where(User.email == payload.email)).first()
    if (
        user is None
        and payload.email == "demo@briefready.ai"
        and payload.password == "Demo@1234"
    ):
        demo_user = User(
            full_name="Demo User",
            email="demo@briefready.ai",
            password_hash=hash_password("Demo@1234"),
        )
        try:
            db.add(demo_user)
            db.commit()
            db.refresh(demo_user)
            user = demo_user
        except IntegrityError:
            db.rollback()
            user = db.scalars(select(User).where(User.email == payload.email)).first()
    t1 = time.perf_counter()
    logger.info("[auth.login] 2. Database user lookup completed in %.2fms", (t1 - t0) * 1000)

    is_valid = user is not None and verify_password(payload.password, user.password_hash)
    t2 = time.perf_counter()
    logger.info("[auth.login] 3. Password verification completed in %.2fms", (t2 - t1) * 1000)

    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    if payload.preferred_language and payload.preferred_language.strip():
        user.preferred_language = payload.preferred_language.strip().lower()
        db.commit()
        db.refresh(user)

    session = create_user_session(db, user.id, remember_me=payload.remember_me)
    t3 = time.perf_counter()
    logger.info("[auth.login] 4. Token generation completed in %.2fms", (t3 - t2) * 1000)

    response = AuthTokenResponse(
        access_token=session.token,
        expires_at=session.expires_at,
        user=UserResponse.model_validate(user),
    )
    t4 = time.perf_counter()
    logger.info("[auth.login] 5. Response returned (total %.2fms)", (t4 - t0) * 1000)
    return response


@router.post("/logout")
def logout(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
    db: Session = Depends(get_db),
) -> dict[str, str]:
    """Revoke the current freelancer session token."""
    if credentials and credentials.credentials:
        session = db.scalars(
            select(UserSession).where(UserSession.token == credentials.credentials.strip())
        ).first()
        if session is not None:
            session.is_active = False
            db.commit()
    return {"message": "Logged out successfully"}


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)) -> UserResponse:
    """Return the authenticated freelancer's profile."""
    return UserResponse.model_validate(current_user)


@router.patch("/me", response_model=UserResponse)
def update_me(
    payload: UserProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserResponse:
    """Update the authenticated freelancer's profile name and/or preferred language."""
    if payload.full_name is not None:
        current_user.full_name = payload.full_name
    if payload.preferred_language is not None and payload.preferred_language.strip():
        current_user.preferred_language = payload.preferred_language.strip().lower()
    db.commit()
    db.refresh(current_user)
    return UserResponse.model_validate(current_user)
