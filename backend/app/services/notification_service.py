import logging
from typing import Optional
from sqlalchemy.orm import Session

from app.models import Notification, SafetyAlert
from app.websocket.manager import manager

logger = logging.getLogger("sentinelkid.notifications")

SEVERITY_TO_SOUND = {
    "LOW": "none",
    "HIGH": "high",
    "CRITICAL": "critical",
    "EXTREME": "extreme",
    "INFO": "none",
}


async def dispatch_alert_notification(
    db: Session,
    alert: SafetyAlert,
    child_name: str,
) -> Notification:
    sound_type = SEVERITY_TO_SOUND.get(alert.severity.upper(), "high")
    sim_prefix = "[SIMULATION] " if alert.is_simulated else ""
    notif = Notification(
        parent_id=alert.parent_id,
        alert_id=alert.id,
        child_id=alert.child_id,
        title=f"{sim_prefix}{alert.severity} Risk Alert: {child_name}",
        message=f"{alert.video_title} flagged for {alert.category.replace('_', ' ')} ({int(alert.confidence * 100)}% confidence).",
        severity=alert.severity,
        channel="websocket",
        sound_type=sound_type,
        is_simulated=alert.is_simulated,
    )
    db.add(notif)
    db.commit()
    db.refresh(notif)

    payload = {
        "type": "safety_alert",
        "priority": alert.priority,
        "sound_type": sound_type,
        "is_simulated": alert.is_simulated,
        "alert": {
            "id": alert.id,
            "child_id": alert.child_id,
            "child_name": child_name,
            "video_activity_id": alert.video_activity_id,
            "title": alert.title,
            "video_title": alert.video_title,
            "video_url": alert.video_url,
            "category": alert.category,
            "severity": alert.severity,
            "confidence": alert.confidence,
            "explanation": alert.explanation,
            "action_taken": alert.action_taken,
            "priority": alert.priority,
            "status": alert.status,
            "is_blocked": alert.is_blocked,
            "is_simulated": alert.is_simulated,
            "created_at": alert.created_at.isoformat(),
        },
        "notification": {
            "id": notif.id,
            "title": notif.title,
            "message": notif.message,
            "severity": notif.severity,
            "sound_type": notif.sound_type,
            "is_read": notif.is_read,
            "created_at": notif.created_at.isoformat(),
        },
    }
    delivered = await manager.send_to_parent(alert.parent_id, payload)
    logger.info(
        "Dispatched alert notification alert_id=%s severity=%s ws_clients=%d simulated=%s",
        alert.id,
        alert.severity,
        delivered,
        alert.is_simulated,
    )
    return notif


async def dispatch_system_notification(
    db: Session,
    parent_id: str,
    title: str,
    message: str,
    severity: str = "HIGH",
    child_id: Optional[str] = None,
) -> Notification:
    sound_type = SEVERITY_TO_SOUND.get(severity.upper(), "none")
    notif = Notification(
        parent_id=parent_id,
        child_id=child_id,
        title=title,
        message=message,
        severity=severity,
        channel="system",
        sound_type=sound_type,
        is_simulated=False,
    )
    db.add(notif)
    db.commit()
    db.refresh(notif)

    await manager.send_to_parent(
        parent_id,
        {
            "type": "system_notification",
            "sound_type": sound_type,
            "notification": {
                "id": notif.id,
                "title": notif.title,
                "message": notif.message,
                "severity": notif.severity,
                "sound_type": notif.sound_type,
                "is_read": notif.is_read,
                "created_at": notif.created_at.isoformat(),
            },
        },
    )
    return notif
