import logging
from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_parent, verify_parent_owns_child
from app.core.database import get_db
from app.models import Child, Parent, ParentalSettings
from app.schemas.children import (
    ChildCreate,
    ChildResponse,
    ChildUpdate,
    ParentalSettingsResponse,
    ParentalSettingsUpdate,
)

logger = logging.getLogger("sentinelkid.children")
router = APIRouter(prefix="/api/children", tags=["Children & Settings"])

AGE_DEFAULTS = {
    "under_7": {"sensitivity": "strict", "limit": 60},
    "7_10": {"sensitivity": "high", "limit": 90},
    "11_13": {"sensitivity": "medium", "limit": 120},
    "14_16": {"sensitivity": "medium", "limit": 150},
    "17_plus": {"sensitivity": "low", "limit": 180},
}


@router.get("", response_model=List[ChildResponse])
def list_children(parent: Parent = Depends(get_current_parent), db: Session = Depends(get_db)):
    children = (
        db.query(Child)
        .filter(Child.parent_id == parent.id, Child.is_active.is_(True))
        .order_by(Child.created_at.asc())
        .all()
    )
    return [ChildResponse.model_validate(c) for c in children]


@router.post("", response_model=ChildResponse, status_code=status.HTTP_201_CREATED)
def create_child(
    payload: ChildCreate,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    child = Child(
        parent_id=parent.id,
        name=payload.name.strip(),
        age_group=payload.age_group,
        avatar_color=payload.avatar_color,
        monitoring_enabled=True,
        disclosure_acknowledged=payload.disclosure_acknowledged,
    )
    db.add(child)
    db.flush()

    defaults = AGE_DEFAULTS.get(payload.age_group, {"sensitivity": "high", "limit": 90})
    settings_row = ParentalSettings(
        child_id=child.id,
        monitoring_enabled=True,
        age_group=payload.age_group,
        sensitivity=defaults["sensitivity"],
        daily_screen_time_limit_minutes=defaults["limit"],
    )
    db.add(settings_row)
    db.commit()
    db.refresh(child)

    logger.info("Created child profile id=%s parent_id=%s age_group=%s", child.id, parent.id, child.age_group)
    return ChildResponse.model_validate(child)


@router.get("/{child_id}", response_model=ChildResponse)
def get_child(
    child_id: str,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    child = verify_parent_owns_child(db, parent, child_id)
    return ChildResponse.model_validate(child)


@router.patch("/{child_id}", response_model=ChildResponse)
def update_child(
    child_id: str,
    payload: ChildUpdate,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    child = verify_parent_owns_child(db, parent, child_id)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(child, field, value)
    if payload.age_group and child.settings:
        child.settings.age_group = payload.age_group
    if payload.monitoring_enabled is not None and child.settings:
        child.settings.monitoring_enabled = payload.monitoring_enabled
    db.commit()
    db.refresh(child)
    return ChildResponse.model_validate(child)


@router.delete("/{child_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_child(
    child_id: str,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    child = verify_parent_owns_child(db, parent, child_id)
    db.delete(child)
    db.commit()


@router.get("/{child_id}/settings", response_model=ParentalSettingsResponse)
def get_child_settings(
    child_id: str,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    child = verify_parent_owns_child(db, parent, child_id)
    if not child.settings:
        settings_row = ParentalSettings(child_id=child.id, age_group=child.age_group)
        db.add(settings_row)
        db.commit()
        db.refresh(settings_row)
        return ParentalSettingsResponse.model_validate(settings_row)
    return ParentalSettingsResponse.model_validate(child.settings)


@router.put("/{child_id}/settings", response_model=ParentalSettingsResponse)
def update_child_settings(
    child_id: str,
    payload: ParentalSettingsUpdate,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    child = verify_parent_owns_child(db, parent, child_id)
    settings_row = child.settings
    if not settings_row:
        settings_row = ParentalSettings(child_id=child.id, age_group=child.age_group)
        db.add(settings_row)
        db.flush()

    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(settings_row, field, value)

    if "age_group" in updates:
        child.age_group = updates["age_group"]
    if "monitoring_enabled" in updates:
        child.monitoring_enabled = updates["monitoring_enabled"]

    db.commit()
    db.refresh(settings_row)
    logger.info("Updated parental settings for child_id=%s", child.id)
    return ParentalSettingsResponse.model_validate(settings_row)
