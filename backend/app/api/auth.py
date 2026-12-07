from datetime import datetime, timezone
import logging
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_child_context, get_current_parent, limiter, verify_parent_owns_child
from app.core.config import settings
from app.core.database import get_db
from app.core.security import create_access_token, hash_password, verify_password
from app.models import Child, Parent
from app.schemas.auth import (
    ChildSessionRequest,
    ChildSessionResponse,
    ParentLoginRequest,
    ParentRegisterRequest,
    ParentResponse,
    TokenResponse,
)

logger = logging.getLogger("sentinelkid.auth")
router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit(settings.RATE_LIMIT_AUTH)
def register_parent(request: Request, payload: ParentRegisterRequest, db: Session = Depends(get_db)):
    if not payload.consent_accepted:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You must accept the SentinelKid monitoring disclosure and privacy notice before creating an account.",
        )
    email = payload.email.lower().strip()
    existing = db.query(Parent).filter(Parent.email == email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists. Try signing in instead.",
        )

    parent = Parent(
        email=email,
        full_name=payload.full_name.strip(),
        password_hash=hash_password(payload.password),
        role="parent",
        consent_accepted=True,
        consent_timestamp=datetime.now(timezone.utc),
        is_demo_account=False,
    )
    db.add(parent)
    db.commit()
    db.refresh(parent)

    token = create_access_token(subject=parent.id, role="parent")
    logger.info("Registered new parent account id=%s email=%s", parent.id, parent.email)
    return TokenResponse(
        access_token=token,
        role="parent",
        parent=ParentResponse.model_validate(parent),
    )


@router.post("/login", response_model=TokenResponse)
@limiter.limit(settings.RATE_LIMIT_AUTH)
def login_parent(request: Request, payload: ParentLoginRequest, db: Session = Depends(get_db)):
    email = payload.email.lower().strip()
    parent = db.query(Parent).filter(Parent.email == email, Parent.is_active.is_(True)).first()
    if not parent or not verify_password(payload.password, parent.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email or password did not match. Check your credentials and try again.",
        )

    token = create_access_token(subject=parent.id, role="parent")
    logger.info("Parent login succeeded id=%s demo=%s", parent.id, parent.is_demo_account)
    return TokenResponse(
        access_token=token,
        role="parent",
        parent=ParentResponse.model_validate(parent),
    )


@router.get("/me", response_model=ParentResponse)
def get_me(parent: Parent = Depends(get_current_parent)):
    return ParentResponse.model_validate(parent)


@router.post("/child-session", response_model=ChildSessionResponse)
def create_child_session(
    payload: ChildSessionRequest,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    child = verify_parent_owns_child(db, parent, payload.child_id)
    token = create_access_token(
        subject=child.id,
        role="child",
        extra_claims={"parent_id": parent.id, "child_id": child.id},
    )
    logger.info("Created child session token parent_id=%s child_id=%s", parent.id, child.id)
    return ChildSessionResponse(
        access_token=token,
        role="child",
        child_id=child.id,
        child_name=child.name,
        age_group=child.age_group,
    )


@router.get("/child-me")
def get_child_me(child: Child = Depends(get_current_child_context)):
    return {
        "id": child.id,
        "name": child.name,
        "age_group": child.age_group,
        "avatar_color": child.avatar_color,
        "monitoring_enabled": child.monitoring_enabled,
        "disclosure_acknowledged": child.disclosure_acknowledged,
    }
