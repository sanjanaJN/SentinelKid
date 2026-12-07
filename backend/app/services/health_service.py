from datetime import datetime, timezone
from typing import List, Optional
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models import Device
from app.schemas.monitoring import SafetyHealthResponse, ServiceHealthItem
from app.websocket.manager import manager


def _ensure_utc(dt: Optional[datetime]) -> Optional[datetime]:
    if dt is None:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt


def compute_device_live_status(device: Device, now: Optional[datetime] = None) -> str:
    if not device.is_paired:
        return "unpaired"
    if device.last_error:
        return "offline"
    if not device.last_heartbeat:
        return "offline"
    now_dt = now or datetime.now(timezone.utc)
    last_hb = _ensure_utc(device.last_heartbeat)
    age_seconds = (now_dt - last_hb).total_seconds()
    if age_seconds <= settings.HEARTBEAT_LIMITED_SECONDS:
        return "online"
    if age_seconds <= settings.HEARTBEAT_OFFLINE_SECONDS:
        return "limited"
    return "offline"


def _check_ai_runtime_available() -> bool:
    if not settings.AI_ENGINE_ENABLED:
        return False
    try:
        import cv2  # noqa: F401
        import faster_whisper  # noqa: F401
        import torch  # noqa: F401
        import transformers  # noqa: F401
        import yt_dlp  # noqa: F401
        return True
    except Exception:
        return False


def evaluate_safety_health(
    db: Session,
    parent_id: Optional[str] = None,
    child_id: Optional[str] = None,
) -> SafetyHealthResponse:
    now = datetime.now(timezone.utc)
    query = db.query(Device).filter(Device.is_paired.is_(True))
    if parent_id:
        query = query.filter(Device.parent_id == parent_id)
    if child_id:
        query = query.filter(Device.child_id == child_id)
    paired_devices = query.all()

    online_count = 0
    limited_count = 0
    latest_hb: Optional[datetime] = None
    last_error: Optional[str] = None

    for dev in paired_devices:
        live_status = compute_device_live_status(dev, now)
        if live_status == "online":
            online_count += 1
        elif live_status == "limited":
            limited_count += 1
        if dev.last_error and not last_error:
            last_error = dev.last_error
        dev_hb = _ensure_utc(dev.last_heartbeat)
        if dev_hb and (latest_hb is None or dev_hb > latest_hb):
            latest_hb = dev_hb

    total_paired = len(paired_devices)
    if total_paired == 0:
        extension_status = "offline"
        extension_detail = "No paired Chrome extension device yet"
    elif online_count > 0:
        extension_status = "active"
        extension_detail = f"{online_count} of {total_paired} paired device(s) sending live heartbeats"
    elif limited_count > 0:
        extension_status = "limited"
        extension_detail = "Extension heartbeat delayed (stale > 45s)"
    else:
        extension_status = "offline"
        extension_detail = last_error or "Extension heartbeat lost (> 90s)"

    ai_ready = _check_ai_runtime_available()
    if ai_ready:
        ai_status = "active"
        ai_detail = "Visual (CLIP/NSFW) and Audio (Whisper/NLP) AI engine ready"
    elif settings.AI_ENGINE_ENABLED:
        ai_status = "offline"
        ai_detail = "AI_ENGINE_ENABLED=true but ML libraries failed to import"
    else:
        ai_status = "limited"
        ai_detail = "AI detection engine disabled in configuration"

    if parent_id:
        ws_connected = manager.has_parent_connection(parent_id)
        ws_status = "active" if ws_connected else "limited"
        ws_detail = "Live WebSocket channel open" if ws_connected else "Dashboard WebSocket idle or disconnected"
    else:
        ws_total = manager.total_parent_connections()
        ws_status = "active" if ws_total > 0 else "limited"
        ws_detail = f"{ws_total} active parent WebSocket connection(s)"

    # Overall 3-state indicator:
    # GREEN ("active") ONLY if backend + extension + AI engine are all active
    if extension_status == "offline":
        protection_state = "offline"
        protection_label = "Protection Offline"
    elif extension_status == "active" and ai_status == "active":
        protection_state = "active"
        protection_label = "Protection Active"
    else:
        protection_state = "limited"
        protection_label = "Monitoring Limited"

    services: List[ServiceHealthItem] = [
        ServiceHealthItem(name="FastAPI Backend", status="active", detail=f"Connected ({settings.database_engine_name})"),
        ServiceHealthItem(name="Chrome Extension", status=extension_status, detail=extension_detail),
        ServiceHealthItem(name="AI Detection Engine", status=ai_status, detail=ai_detail),
        ServiceHealthItem(name="Realtime Notifications", status=ws_status, detail=ws_detail),
    ]

    return SafetyHealthResponse(
        protection_state=protection_state,
        protection_label=protection_label,
        backend_status="active",
        database_engine=settings.database_engine_name,
        ai_engine_status=ai_status,
        ai_engine_enabled=settings.AI_ENGINE_ENABLED,
        extension_status=extension_status,
        websocket_status=ws_status,
        last_heartbeat=latest_hb,
        connected_devices=online_count,
        total_paired_devices=total_paired,
        services=services,
    )
