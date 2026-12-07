from datetime import date, datetime, timedelta, timezone
import logging
from typing import List
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_device, get_current_parent, limiter, verify_parent_owns_child
from app.core.constants import FRIENDLY_BLOCK_MESSAGE
from app.core.database import get_db
from app.core.security import generate_device_token, generate_pairing_code, hash_token
from app.models import Device, MonitoringSession, Parent, SafetyAlert, ScreenTime, VideoActivity
from app.schemas.devices import (
    DeviceCreatePairingRequest,
    DevicePairExchangeRequest,
    DevicePairExchangeResponse,
    DevicePairingCodeResponse,
    DeviceResponse,
    HeartbeatRequest,
    HeartbeatResponse,
)
from app.services.health_service import compute_device_live_status, evaluate_safety_health
from app.services.notification_service import dispatch_system_notification

logger = logging.getLogger("sentinelkid.devices")
router = APIRouter(prefix="/api/devices", tags=["Devices & Pairing"])


@router.get("", response_model=List[DeviceResponse])
def list_devices(parent: Parent = Depends(get_current_parent), db: Session = Depends(get_db)):
    devices = (
        db.query(Device)
        .filter(Device.parent_id == parent.id)
        .order_by(Device.created_at.desc())
        .all()
    )
    now = datetime.now(timezone.utc)
    result = []
    for dev in devices:
        live_status = compute_device_live_status(dev, now)
        if dev.status != live_status:
            dev.status = live_status
        item = DeviceResponse.model_validate(dev)
        item.child_name = dev.child.name if dev.child else None
        result.append(item)
    db.commit()
    return result


@router.post("/pairing-code", response_model=DevicePairingCodeResponse, status_code=status.HTTP_201_CREATED)
def generate_device_pairing_code(
    payload: DeviceCreatePairingRequest,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    child = verify_parent_owns_child(db, parent, payload.child_id)
    raw_code = generate_pairing_code(6)
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=15)

    device = Device(
        parent_id=parent.id,
        child_id=child.id,
        device_name=payload.device_name.strip(),
        browser="chrome",
        pairing_code_hash=hash_token(raw_code),
        pairing_expires_at=expires_at,
        is_paired=False,
        status="unpaired",
    )
    db.add(device)
    db.commit()
    db.refresh(device)

    logger.info("Generated one-time pairing code for child_id=%s device_id=%s", child.id, device.id)
    return DevicePairingCodeResponse(
        device_id=device.id,
        child_id=child.id,
        device_name=device.device_name,
        pairing_code=raw_code,
        expires_at=expires_at,
    )


@router.post("/pair", response_model=DevicePairExchangeResponse)
@limiter.limit("15/minute")
def pair_extension_device(
    request: Request,
    payload: DevicePairExchangeRequest,
    db: Session = Depends(get_db),
):
    normalized_code = payload.pairing_code.strip().upper().replace("-", "").replace(" ", "")
    code_hash = hash_token(normalized_code)
    device = db.query(Device).filter(Device.pairing_code_hash == code_hash, Device.is_paired.is_(False)).first()
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pairing code not recognized or already used. Generate a new code in the Parent Dashboard.",
        )

    now = datetime.now(timezone.utc)
    expires_at = device.pairing_expires_at
    if expires_at and expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at and expires_at < now:
        raise HTTPException(
            status_code=status.HTTP_410_GONE,
            detail="Pairing code expired. Generate a fresh code in the Parent Dashboard.",
        )

    raw_token = generate_device_token()
    device.device_token_hash = hash_token(raw_token)
    device.pairing_code_hash = None
    device.is_paired = True
    device.status = "online"
    device.last_heartbeat = now
    device.last_error = None
    if payload.device_name:
        device.device_name = payload.device_name.strip()
    if payload.extension_version:
        device.extension_version = payload.extension_version.strip()

    session = MonitoringSession(
        child_id=device.child_id,
        device_id=device.id,
        platform="youtube",
        status="active",
        started_at=now,
        last_heartbeat=now,
    )
    db.add(session)
    db.commit()
    db.refresh(device)

    logger.info("Paired Chrome extension device_id=%s child_id=%s", device.id, device.child_id)
    return DevicePairExchangeResponse(
        device_id=device.id,
        child_id=device.child_id,
        child_name=device.child.name,
        age_group=device.child.age_group,
        device_name=device.device_name,
        device_token=raw_token,
        status=device.status,
    )


@router.delete("/{device_id}", status_code=status.HTTP_204_NO_CONTENT)
def revoke_device(
    device_id: str,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    device = db.query(Device).filter(Device.id == device_id, Device.parent_id == parent.id).first()
    if not device:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found.")
    db.delete(device)
    db.commit()


@router.post("/heartbeat", response_model=HeartbeatResponse)
async def extension_heartbeat(
    payload: HeartbeatRequest,
    device: Device = Depends(get_current_device),
    db: Session = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    device.last_heartbeat = now
    device.status = "online" if not payload.error_message else "offline"
    device.last_error = payload.error_message
    if payload.extension_version:
        device.extension_version = payload.extension_version

    # Update or open monitoring session
    session = (
        db.query(MonitoringSession)
        .filter(MonitoringSession.device_id == device.id, MonitoringSession.status == "active")
        .order_by(MonitoringSession.started_at.desc())
        .first()
    )
    if not session:
        session = MonitoringSession(
            child_id=device.child_id,
            device_id=device.id,
            platform=payload.platform,
            status="active",
            started_at=now,
            last_heartbeat=now,
        )
        db.add(session)
    else:
        session.last_heartbeat = now
        session.platform = payload.platform
        if payload.error_message:
            session.error_message = payload.error_message

    # Update daily screen time when playing
    today = date.today()
    screen_time = (
        db.query(ScreenTime)
        .filter(
            ScreenTime.child_id == device.child_id,
            ScreenTime.date == today,
            ScreenTime.platform == payload.platform,
        )
        .first()
    )
    if not screen_time:
        screen_time = ScreenTime(
            child_id=device.child_id,
            date=today,
            platform=payload.platform,
            minutes_watched=0,
            videos_count=0,
            alerts_count=0,
        )
        db.add(screen_time)

    if payload.watched_delta_seconds > 0 and payload.is_playing:
        # Increment watched seconds on latest matching VideoActivity if present
        if payload.current_video_id:
            activity = (
                db.query(VideoActivity)
                .filter(
                    VideoActivity.child_id == device.child_id,
                    VideoActivity.video_id == payload.current_video_id,
                )
                .order_by(VideoActivity.started_at.desc())
                .first()
            )
            if activity:
                activity.watched_seconds += payload.watched_delta_seconds
        added_minutes = max(0, round(payload.watched_delta_seconds / 60))
        if added_minutes == 0 and payload.watched_delta_seconds >= 25:
            # Avoid losing partial minute heartbeats over long sessions; accumulate only if >= 30s
            added_minutes = 1 if payload.watched_delta_seconds >= 30 else 0
        screen_time.minutes_watched += added_minutes

    db.commit()

    # Check parental settings and active blocked video
    child = device.child
    settings_row = child.settings
    monitoring_enabled = bool(child.monitoring_enabled and (settings_row.monitoring_enabled if settings_row else True))
    daily_limit = settings_row.daily_screen_time_limit_minutes if settings_row else 90

    total_today_minutes = sum(
        row.minutes_watched
        for row in db.query(ScreenTime).filter(ScreenTime.child_id == child.id, ScreenTime.date == today).all()
    )
    limit_reached = total_today_minutes >= daily_limit

    active_block_video_id = None
    active_block_message = None
    if payload.current_video_id:
        blocked_alert = (
            db.query(SafetyAlert)
            .join(VideoActivity, SafetyAlert.video_activity_id == VideoActivity.id)
            .filter(
                SafetyAlert.child_id == child.id,
                SafetyAlert.is_blocked.is_(True),
                VideoActivity.video_id == payload.current_video_id,
                VideoActivity.is_released.is_(False),
            )
            .order_by(SafetyAlert.created_at.desc())
            .first()
        )
        if blocked_alert:
            active_block_video_id = payload.current_video_id
            active_block_message = FRIENDLY_BLOCK_MESSAGE

    health = evaluate_safety_health(db, child_id=child.id)
    logger.debug(
        "Heartbeat device_id=%s child=%s state=%s playing=%s video=%s",
        device.id,
        child.name,
        health.protection_state,
        payload.is_playing,
        payload.current_video_id,
    )

    return HeartbeatResponse(
        device_id=device.id,
        child_id=child.id,
        child_name=child.name,
        protection_state=health.protection_state,
        monitoring_enabled=monitoring_enabled,
        daily_limit_minutes=daily_limit,
        today_minutes_watched=total_today_minutes,
        screen_time_limit_reached=limit_reached,
        active_block_video_id=active_block_video_id,
        active_block_message=active_block_message,
        server_time=now,
    )


@router.post("/report-failure")
async def report_extension_failure(
    payload: HeartbeatRequest,
    device: Device = Depends(get_current_device),
    db: Session = Depends(get_db),
):
    device.status = "offline"
    device.last_error = payload.error_message or "Chrome extension reported a monitoring interruption."
    db.commit()
    await dispatch_system_notification(
        db=db,
        parent_id=device.parent_id,
        child_id=device.child_id,
        title=f"Monitoring Interrupted: {device.child.name}",
        message=device.last_error,
        severity="HIGH",
    )
    return {"acknowledged": True, "status": device.status}
