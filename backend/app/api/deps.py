from typing import Optional
from fastapi import Depends, Header, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from slowapi import Limiter
from slowapi.util import get_remote_address
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_access_token, hash_token
from app.models import Child, Device, Parent

limiter = Limiter(key_func=get_remote_address)
bearer_scheme = HTTPBearer(auto_error=False)


def get_current_parent(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> Parent:
    if not credentials or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Sign in with a parent account.",
        )
    payload = decode_access_token(credentials.credentials)
    if not payload or payload.get("role") != "parent":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired parent authentication token.",
        )
    parent = db.query(Parent).filter(Parent.id == payload.get("sub"), Parent.is_active.is_(True)).first()
    if not parent:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Parent account not found or inactive.",
        )
    return parent


def get_current_child_context(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> Child:
    if not credentials or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required to view child dashboard.",
        )
    payload = decode_access_token(credentials.credentials)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired session token.",
        )
    role = payload.get("role")
    if role == "child":
        child_id = payload.get("child_id") or payload.get("sub")
        child = db.query(Child).filter(Child.id == child_id, Child.is_active.is_(True)).first()
        if not child:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Child profile not found.")
        return child
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="Child session token required.",
    )


def get_current_device(
    x_device_token: Optional[str] = Header(default=None, alias="X-Device-Token"),
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> Device:
    raw_token = x_device_token or (credentials.credentials if credentials else None)
    if not raw_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing extension device token. Pair this browser in Options first.",
        )
    token_hash = hash_token(raw_token)
    device = db.query(Device).filter(Device.device_token_hash == token_hash, Device.is_paired.is_(True)).first()
    if not device:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or revoked extension device token. Re-pair using a fresh code from the Parent Dashboard.",
        )
    return device


def verify_parent_owns_child(db: Session, parent: Parent, child_id: str) -> Child:
    child = (
        db.query(Child)
        .filter(Child.id == child_id, Child.parent_id == parent.id, Child.is_active.is_(True))
        .first()
    )
    if not child:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Child profile not found for this parent account.",
        )
    return child
