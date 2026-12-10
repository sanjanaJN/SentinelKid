from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
import logging
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.api.deps import get_current_parent, verify_parent_owns_child
from app.core.config import settings
from app.core.database import get_db
from app.models import (
    Child,
    Detection,
    Feedback,
    Notification,
    Parent,
    SafetyAlert,
    ScreenTime,
    VideoActivity,
)
from app.schemas.alerts import (
    AlertReleaseResponse,
    AnalyticsResponse,
    FeedbackCreateRequest,
    FeedbackResponse,
    NotificationResponse,
    OverviewResponse,
    SafetyAlertResponse,
    SimulatedAlertRequest,
)
from app.services.health_service import evaluate_safety_health
from app.services.notification_service import dispatch_alert_notification
from app.services.report_service import build_safety_report_pdf
from app.websocket.manager import manager

logger = logging.getLogger("sentinelkid.alerts")
router = APIRouter(prefix="/api/alerts", tags=["Alerts, Analytics & Notifications"])


def _alert_to_response(alert: SafetyAlert) -> SafetyAlertResponse:
    item = SafetyAlertResponse.model_validate(alert)
    item.child_name = alert.child.name if alert.child else None
    return item


@router.get("/overview", response_model=OverviewResponse)
def get_parent_overview(
    child_id: Optional[str] = Query(default=None),
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    if child_id:
        verify_parent_owns_child(db, parent, child_id)

    video_query = (
        db.query(VideoActivity)
        .join(Child, VideoActivity.child_id == Child.id)
        .filter(Child.parent_id == parent.id)
    )
    alert_query = db.query(SafetyAlert).filter(SafetyAlert.parent_id == parent.id)

    if child_id:
        video_query = video_query.filter(VideoActivity.child_id == child_id)
        alert_query = alert_query.filter(SafetyAlert.child_id == child_id)

    total_videos = video_query.count()
    all_alerts = alert_query.order_by(SafetyAlert.created_at.desc()).all()
    high_count = sum(1 for a in all_alerts if a.severity == "HIGH")
    critical_count = sum(1 for a in all_alerts if a.severity == "CRITICAL")
    extreme_count = sum(1 for a in all_alerts if a.severity == "EXTREME")
    unread_count = sum(1 for a in all_alerts if a.status == "unread")

    today = date.today()
    st_query = (
        db.query(ScreenTime)
        .join(Child, ScreenTime.child_id == Child.id)
        .filter(Child.parent_id == parent.id, ScreenTime.date == today)
    )
    if child_id:
        st_query = st_query.filter(ScreenTime.child_id == child_id)
    today_minutes = sum(r.minutes_watched for r in st_query.all())

    health = evaluate_safety_health(db, parent_id=parent.id, child_id=child_id)
    recent_videos = video_query.order_by(VideoActivity.started_at.desc()).limit(6).all()

    return OverviewResponse(
        total_videos_monitored=total_videos,
        total_alerts=len(all_alerts),
        high_risk_count=high_count,
        critical_count=critical_count,
        extreme_count=extreme_count,
        unread_alerts_count=unread_count,
        today_screen_time_minutes=today_minutes,
        protection_state=health.protection_state,
        protection_label=health.protection_label,
        ai_engine_status=health.ai_engine_status,
        extension_status=health.extension_status,
        recent_activities=[
            {
                "id": v.id,
                "child_id": v.child_id,
                "child_name": v.child.name if v.child else None,
                "platform": v.platform,
                "video_title": v.video_title,
                "video_url": v.video_url,
                "risk_level": v.risk_level,
                "action_taken": v.action_taken,
                "is_simulated": v.is_simulated,
                "started_at": v.started_at,
            }
            for v in recent_videos
        ],
        recent_alerts=[_alert_to_response(a) for a in all_alerts[:6]],
    )


@router.get("", response_model=List[SafetyAlertResponse])
def list_alerts(
    child_id: Optional[str] = Query(default=None),
    severity: Optional[str] = Query(default=None),
    status_filter: Optional[str] = Query(default=None, alias="status"),
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    query = db.query(SafetyAlert).filter(SafetyAlert.parent_id == parent.id)
    if child_id:
        verify_parent_owns_child(db, parent, child_id)
        query = query.filter(SafetyAlert.child_id == child_id)
    if severity:
        query = query.filter(SafetyAlert.severity == severity.upper())
    if status_filter:
        query = query.filter(SafetyAlert.status == status_filter.lower())
    alerts = query.order_by(SafetyAlert.created_at.desc()).limit(100).all()
    return [_alert_to_response(a) for a in alerts]


@router.get("/notifications/history", response_model=List[NotificationResponse])
def get_notification_history(
    limit: int = Query(default=40, ge=1, le=200),
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(Notification)
        .filter(Notification.parent_id == parent.id)
        .order_by(Notification.created_at.desc())
        .limit(limit)
        .all()
    )
    return [NotificationResponse.model_validate(r) for r in rows]


@router.post("/notifications/{notification_id}/read", response_model=NotificationResponse)
def mark_notification_read(
    notification_id: str,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    notif = (
        db.query(Notification)
        .filter(Notification.id == notification_id, Notification.parent_id == parent.id)
        .first()
    )
    if not notif:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found.")
    notif.is_read = True
    db.commit()
    db.refresh(notif)
    return NotificationResponse.model_validate(notif)


@router.get("/analytics/summary", response_model=AnalyticsResponse)
def get_analytics_summary(
    child_id: Optional[str] = Query(default=None),
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    if child_id:
        verify_parent_owns_child(db, parent, child_id)

    alert_query = db.query(SafetyAlert).filter(SafetyAlert.parent_id == parent.id)
    video_query = (
        db.query(VideoActivity)
        .join(Child, VideoActivity.child_id == Child.id)
        .filter(Child.parent_id == parent.id)
    )
    st_query = (
        db.query(ScreenTime)
        .join(Child, ScreenTime.child_id == Child.id)
        .filter(Child.parent_id == parent.id)
    )

    if child_id:
        alert_query = alert_query.filter(SafetyAlert.child_id == child_id)
        video_query = video_query.filter(VideoActivity.child_id == child_id)
        st_query = st_query.filter(ScreenTime.child_id == child_id)

    alerts = alert_query.all()
    videos = video_query.all()
    screen_rows = st_query.all()

    sev_counts = defaultdict(int)
    cat_counts = defaultdict(int)
    for a in alerts:
        sev_counts[a.severity] += 1
        cat_counts[a.category] += 1

    severity_distribution = [
        {"severity": sev, "count": sev_counts[sev]}
        for sev in ["LOW", "HIGH", "CRITICAL", "EXTREME"]
        if sev_counts[sev] > 0
    ]
    category_stats = [
        {"category": cat.replace("_", " ").title(), "raw_category": cat, "count": cnt}
        for cat, cnt in sorted(cat_counts.items(), key=lambda x: x[1], reverse=True)
    ]

    # Last 7 days trend
    today = date.today()
    days = [today - timedelta(days=i) for i in range(6, -1, -1)]
    weekly_trends = []
    screen_time_by_day = []
    for d in days:
        label = d.strftime("%a")
        day_videos = sum(1 for v in videos if v.started_at.date() == d)
        day_alerts = sum(1 for a in alerts if a.created_at.date() == d)
        day_minutes = sum(r.minutes_watched for r in screen_rows if r.date == d)
        weekly_trends.append({"day": label, "videos": day_videos, "alerts": day_alerts})
        screen_time_by_day.append({"day": label, "minutes": day_minutes})

    platform_counts = defaultdict(int)
    for v in videos:
        platform_counts[v.platform] += 1
    top_platforms = [
        {"platform": plat.title(), "videos": cnt}
        for plat, cnt in sorted(platform_counts.items(), key=lambda x: x[1], reverse=True)
    ]

    today_videos = sum(1 for v in videos if v.started_at.date() == today)
    today_alerts = [a for a in alerts if a.created_at.date() == today]
    today_minutes = sum(r.minutes_watched for r in screen_rows if r.date == today)

    top_cat = None
    if today_alerts:
        t_cats = defaultdict(int)
        for a in today_alerts:
            t_cats[a.category] += 1
        top_cat = max(t_cats.items(), key=lambda x: x[1])[0].replace("_", " ").title()

    suggestions = []
    if len(today_alerts) > 0:
        suggestions.append("Review flagged alerts and confirm whether each was accurate.")
    if today_minutes >= 90:
        suggestions.append("Screen time today is high; consider reminding your child to take a break.")
    if not suggestions:
        suggestions.append("No alerts today. Keep regular check-ins about safe browsing habits.")

    return AnalyticsResponse(
        severity_distribution=severity_distribution,
        category_stats=category_stats,
        weekly_trends=weekly_trends,
        screen_time_by_day=screen_time_by_day,
        top_platforms=top_platforms,
        daily_summary={
            "date": today.isoformat(),
            "videos_monitored": today_videos,
            "alerts_detected": len(today_alerts),
            "top_category": top_cat or "None",
            "screen_time_minutes": today_minutes,
            "suggested_actions": suggestions,
        },
    )


@router.get("/report/pdf")
def download_safety_report_pdf(
    child_id: Optional[str] = Query(default=None),
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    if child_id:
        verify_parent_owns_child(db, parent, child_id)
    pdf_bytes = build_safety_report_pdf(db, parent, child_id=child_id)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="sentinelkid-safety-report.pdf"'},
    )


@router.get("/{alert_id}", response_model=dict)
def get_alert_detail(
    alert_id: str,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    alert = (
        db.query(SafetyAlert)
        .filter(SafetyAlert.id == alert_id, SafetyAlert.parent_id == parent.id)
        .first()
    )
    if not alert:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found.")

    feedback = (
        db.query(Feedback)
        .filter(Feedback.alert_id == alert.id)
        .order_by(Feedback.created_at.desc())
        .all()
    )
    detection = alert.detection
    return {
        "alert": _alert_to_response(alert).model_dump(),
        "detection": {
            "id": detection.id,
            "risk_score": detection.risk_score,
            "visual_score": detection.visual_score,
            "audio_score": detection.audio_score,
            "recommended_action": detection.recommended_action,
            "model_details": detection.model_details,
            "is_simulated": detection.is_simulated,
        }
        if detection
        else None,
        "feedback": [FeedbackResponse.model_validate(f).model_dump() for f in feedback],
    }


@router.post("/{alert_id}/review", response_model=SafetyAlertResponse)
def mark_alert_reviewed(
    alert_id: str,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    alert = (
        db.query(SafetyAlert)
        .filter(SafetyAlert.id == alert_id, SafetyAlert.parent_id == parent.id)
        .first()
    )
    if not alert:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found.")
    alert.status = "reviewed"
    alert.reviewed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(alert)
    return _alert_to_response(alert)


@router.post("/{alert_id}/release", response_model=AlertReleaseResponse)
async def release_blocked_video(
    alert_id: str,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    alert = (
        db.query(SafetyAlert)
        .filter(SafetyAlert.id == alert_id, SafetyAlert.parent_id == parent.id)
        .first()
    )
    if not alert:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found.")

    now = datetime.now(timezone.utc)
    alert.is_blocked = False
    alert.status = "released"
    alert.reviewed_at = now
    alert.action_taken = "Released by parent"

    activity = alert.video_activity
    released_video_id = activity.video_id if activity else None
    if activity:
        activity.is_released = True
        activity.released_by_parent_id = parent.id
        activity.released_at = now
        activity.action_taken = "released"

    # Also release any earlier duplicate blocked activities/alerts for the same (child_id, video_id)
    if released_video_id:
        matching_acts = (
            db.query(VideoActivity)
            .filter(
                VideoActivity.child_id == alert.child_id,
                VideoActivity.video_id == released_video_id,
            )
            .all()
        )
        matching_act_ids = [a.id for a in matching_acts]
        for a in matching_acts:
            a.is_released = True
            a.released_by_parent_id = parent.id
            a.released_at = now
            if a.action_taken in {"blocked", "paused"}:
                a.action_taken = "released"
        if matching_act_ids:
            other_alerts = (
                db.query(SafetyAlert)
                .filter(
                    SafetyAlert.child_id == alert.child_id,
                    SafetyAlert.video_activity_id.in_(matching_act_ids),
                    SafetyAlert.is_blocked.is_(True),
                )
                .all()
            )
            for oa in other_alerts:
                oa.is_blocked = False
                oa.status = "released"
                oa.reviewed_at = now
                oa.action_taken = "Released by parent"

    db.commit()

    if activity:
        await manager.send_to_child(
            alert.child_id,
            {
                "type": "video_released",
                "video_id": activity.video_id,
                "alert_id": alert.id,
            },
        )
    logger.info("Parent released blocked video alert_id=%s child_id=%s", alert.id, alert.child_id)

    return AlertReleaseResponse(
        alert_id=alert.id,
        video_activity_id=alert.video_activity_id,
        status=alert.status,
        is_blocked=alert.is_blocked,
        released_at=now,
        message="Video block removed. Child may resume playback.",
    )


@router.post("/{alert_id}/feedback", response_model=FeedbackResponse, status_code=status.HTTP_201_CREATED)
def submit_alert_feedback(
    alert_id: str,
    payload: FeedbackCreateRequest,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    alert = (
        db.query(SafetyAlert)
        .filter(SafetyAlert.id == alert_id, SafetyAlert.parent_id == parent.id)
        .first()
    )
    if not alert:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found.")

    entry = Feedback(
        alert_id=alert.id,
        parent_id=parent.id,
        verdict=payload.verdict,
        notes=payload.notes,
    )
    db.add(entry)
    if alert.status == "unread":
        alert.status = "reviewed"
        alert.reviewed_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(entry)
    logger.info("Stored evaluation feedback alert_id=%s verdict=%s (no auto-retraining)", alert.id, payload.verdict)
    return FeedbackResponse.model_validate(entry)


@router.post("/simulate", response_model=SafetyAlertResponse, status_code=status.HTTP_201_CREATED)
async def create_simulated_alert(
    payload: SimulatedAlertRequest,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    """Explicitly labelled SIMULATION endpoint for testing notifications and blocking flow."""
    if not settings.SIMULATION_MODE_ALLOWED:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Simulation mode is disabled.")

    child = verify_parent_owns_child(db, parent, payload.child_id)
    title = payload.video_title if payload.video_title.startswith("[SIMULATION]") else f"[SIMULATION] {payload.video_title}"
    should_block = payload.severity in {"HIGH", "CRITICAL", "EXTREME"}
    priority = "emergency" if payload.severity in {"CRITICAL", "EXTREME"} else "high"
    action = "Video paused & blocked (SIMULATION)" if should_block else "Logged for review (SIMULATION)"

    activity = VideoActivity(
        child_id=child.id,
        platform="youtube",
        video_id=payload.video_id,
        video_title=title,
        video_url=payload.video_url,
        risk_level=payload.severity,
        action_taken="blocked" if should_block else "monitored",
        analysis_status="simulated",
        is_simulated=True,
    )
    db.add(activity)
    db.flush()

    explanation = (
        f"[SIMULATION] Synthetic {payload.severity} alert generated for testing real-time "
        f"WebSocket notifications and blocking overlay ({payload.category.replace('_', ' ')}). "
        "This is NOT an AI model prediction."
    )
    detection = Detection(
        video_activity_id=activity.id,
        child_id=child.id,
        category=payload.category,
        severity=payload.severity,
        confidence=payload.confidence,
        risk_score=round(payload.confidence * 100, 1),
        explanation=explanation,
        recommended_action=action,
        model_details={"mode": "SIMULATION", "source": "api_simulate_endpoint"},
        is_simulated=True,
    )
    db.add(detection)
    db.flush()

    alert = SafetyAlert(
        parent_id=parent.id,
        child_id=child.id,
        video_activity_id=activity.id,
        detection_id=detection.id,
        title=f"[SIMULATION] {payload.severity} {payload.category.replace('_', ' ').title()}",
        video_title=title,
        video_url=payload.video_url,
        category=payload.category,
        severity=payload.severity,
        confidence=payload.confidence,
        explanation=explanation,
        action_taken=action,
        priority=priority,
        status="unread",
        is_blocked=should_block,
        is_simulated=True,
    )
    db.add(alert)
    db.commit()
    db.refresh(alert)

    await dispatch_alert_notification(db, alert, child.name)
    return _alert_to_response(alert)
