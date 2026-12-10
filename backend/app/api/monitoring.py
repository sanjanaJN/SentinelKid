from datetime import date, datetime, timedelta, timezone
import logging
from typing import List, Optional
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import (
    get_current_child_context,
    get_current_device,
    get_current_parent,
    verify_parent_owns_child,
)
from app.core.config import settings
from app.core.constants import FRIENDLY_BLOCK_MESSAGE
from app.core.database import get_db
from app.models import Child, Device, Parent, SafetyAlert, ScreenTime, VideoActivity
from app.schemas.monitoring import (
    SafetyHealthResponse,
    VideoActivityResponse,
    VideoDecisionResponse,
    VideoStartRequest,
)
from app.services.analysis_pipeline import run_video_analysis_for_activity
from app.services.health_service import evaluate_safety_health

logger = logging.getLogger("sentinelkid.monitoring")
router = APIRouter(prefix="/api/monitoring", tags=["Monitoring & Health"])

SAFE_TIPS = [
    "Take a short stretch break every 30 minutes to rest your eyes.",
    "Never share your real name, school, or address in video comments.",
    "If a video makes you feel uncomfortable, close it and tell a parent.",
    "Ask a parent before clicking links in video descriptions.",
]


@router.post("/video-start", response_model=VideoDecisionResponse)
def report_video_start(
    payload: VideoStartRequest,
    background_tasks: BackgroundTasks,
    device: Device = Depends(get_current_device),
    db: Session = Depends(get_db),
):
    child = device.child
    settings_row = child.settings
    monitoring_enabled = bool(child.monitoring_enabled and (settings_row.monitoring_enabled if settings_row else True))

    # Check if an earlier block exists and has NOT been released
    existing_block = (
        db.query(SafetyAlert)
        .join(VideoActivity, SafetyAlert.video_activity_id == VideoActivity.id)
        .filter(
            SafetyAlert.child_id == child.id,
            VideoActivity.video_id == payload.video_id,
            SafetyAlert.is_blocked.is_(True),
            VideoActivity.is_released.is_(False),
        )
        .order_by(SafetyAlert.created_at.desc())
        .first()
    )

    # Check if a parent explicitly released this video so child can watch it without re-blocking
    existing_release = (
        db.query(VideoActivity)
        .filter(
            VideoActivity.child_id == child.id,
            VideoActivity.video_id == payload.video_id,
            VideoActivity.is_released.is_(True),
        )
        .order_by(VideoActivity.released_at.desc(), VideoActivity.started_at.desc())
        .first()
    )

    today = date.today()
    screen_time = (
        db.query(ScreenTime)
        .filter(
            ScreenTime.child_id == child.id,
            ScreenTime.date == today,
            ScreenTime.platform == payload.platform,
        )
        .first()
    )
    if not screen_time:
        screen_time = ScreenTime(
            child_id=child.id,
            date=today,
            platform=payload.platform,
            minutes_watched=0,
            videos_count=0,
            alerts_count=0,
        )
        db.add(screen_time)
    screen_time.videos_count += 1

    if existing_block:
        activity = VideoActivity(
            child_id=child.id,
            device_id=device.id,
            platform=payload.platform,
            video_id=payload.video_id,
            video_title=payload.video_title.strip(),
            video_url=payload.video_url.strip(),
            channel_name=payload.channel_name,
            duration_seconds=payload.duration_seconds,
            risk_level=existing_block.severity,
            action_taken="blocked",
            analysis_status="completed",
            is_released=False,
            is_simulated=existing_block.is_simulated,
        )
        db.add(activity)
        db.commit()
        db.refresh(activity)

        return VideoDecisionResponse(
            video_activity_id=activity.id,
            video_id=activity.video_id,
            risk_level=existing_block.severity,
            action="block",
            should_block=True,
            should_pause=True,
            analysis_status="completed",
            category=existing_block.category,
            confidence=existing_block.confidence,
            explanation=existing_block.explanation,
            block_message=FRIENDLY_BLOCK_MESSAGE,
            is_released=False,
            is_simulated=existing_block.is_simulated,
        )

    if existing_release:
        activity = VideoActivity(
            child_id=child.id,
            device_id=device.id,
            platform=payload.platform,
            video_id=payload.video_id,
            video_title=payload.video_title.strip(),
            video_url=payload.video_url.strip(),
            channel_name=payload.channel_name,
            duration_seconds=payload.duration_seconds,
            risk_level="NONE",
            action_taken="released",
            analysis_status="released",
            is_released=True,
            released_by_parent_id=existing_release.released_by_parent_id,
            released_at=existing_release.released_at,
            is_simulated=existing_release.is_simulated,
        )
        db.add(activity)
        device.last_heartbeat = datetime.now(timezone.utc)
        device.status = "online"
        db.commit()
        db.refresh(activity)

        return VideoDecisionResponse(
            video_activity_id=activity.id,
            video_id=activity.video_id,
            risk_level="NONE",
            action="allow",
            should_block=False,
            should_pause=False,
            analysis_status="released",
            explanation="Allowed by parent release.",
            is_released=True,
            is_simulated=existing_release.is_simulated,
        )

    # Normal monitoring activity recording (AI analysis runs in background when enabled)
    will_analyze = bool(settings.AI_ENGINE_ENABLED and monitoring_enabled)

    # Deduplicate rapid browser events (page load + video play + yt-navigate) for the same in-flight video
    if will_analyze:
        cutoff = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(seconds=60)
        in_flight = (
            db.query(VideoActivity)
            .filter(
                VideoActivity.child_id == child.id,
                VideoActivity.video_id == payload.video_id,
                VideoActivity.analysis_status == "analyzing",
                VideoActivity.started_at >= cutoff,
            )
            .order_by(VideoActivity.started_at.desc())
            .first()
        )
        if in_flight:
            device.last_heartbeat = datetime.now(timezone.utc)
            device.status = "online"
            db.commit()
            return VideoDecisionResponse(
                video_activity_id=in_flight.id,
                video_id=in_flight.video_id,
                risk_level=in_flight.risk_level,
                action="monitor",
                should_block=False,
                should_pause=False,
                analysis_status="analyzing",
                explanation="AI screening already in progress for this video.",
                is_released=False,
                is_simulated=False,
            )

    analysis_status = "analyzing" if will_analyze else "disabled"
    explanation = (
        "Queued for visual (CLIP/NSFW) and spoken audio (Whisper/NLP) safety screening."
        if will_analyze
        else "Monitoring paused or AI engine disabled."
    )

    activity = VideoActivity(
        child_id=child.id,
        device_id=device.id,
        platform=payload.platform,
        video_id=payload.video_id,
        video_title=payload.video_title.strip(),
        video_url=payload.video_url.strip(),
        channel_name=payload.channel_name,
        duration_seconds=payload.duration_seconds,
        risk_level="NONE",
        action_taken="monitored" if monitoring_enabled else "allowed",
        analysis_status=analysis_status,
        is_released=False,
        is_simulated=False,
    )
    db.add(activity)
    device.last_heartbeat = datetime.now(timezone.utc)
    device.status = "online"
    db.commit()
    db.refresh(activity)

    if will_analyze:
        background_tasks.add_task(run_video_analysis_for_activity, activity.id)

    logger.info(
        "Recorded video start child=%s platform=%s video_id=%s will_analyze=%s",
        child.name,
        payload.platform,
        payload.video_id,
        will_analyze,
    )

    return VideoDecisionResponse(
        video_activity_id=activity.id,
        video_id=activity.video_id,
        risk_level="NONE",
        action="monitor" if monitoring_enabled else "allow",
        should_block=False,
        should_pause=False,
        analysis_status=analysis_status,
        explanation=explanation,
        is_released=False,
        is_simulated=False,
    )


@router.get("/decision/{video_id}", response_model=VideoDecisionResponse)
def get_video_decision(
    video_id: str,
    device: Device = Depends(get_current_device),
    db: Session = Depends(get_db),
):
    activity = (
        db.query(VideoActivity)
        .filter(VideoActivity.child_id == device.child_id, VideoActivity.video_id == video_id)
        .order_by(VideoActivity.started_at.desc())
        .first()
    )
    if not activity:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Video activity not found.")

    latest_alert = (
        db.query(SafetyAlert)
        .filter(SafetyAlert.video_activity_id == activity.id)
        .order_by(SafetyAlert.created_at.desc())
        .first()
    )
    if not latest_alert:
        latest_alert = (
            db.query(SafetyAlert)
            .join(VideoActivity, SafetyAlert.video_activity_id == VideoActivity.id)
            .filter(
                SafetyAlert.child_id == device.child_id,
                VideoActivity.video_id == video_id,
            )
            .order_by(SafetyAlert.created_at.desc())
            .first()
        )
    is_released = bool(activity.is_released or (latest_alert and latest_alert.status == "released"))
    is_blocked = bool(latest_alert and latest_alert.is_blocked and not is_released)
    is_paused = is_blocked or (not is_released and activity.action_taken == "paused")

    return VideoDecisionResponse(
        video_activity_id=activity.id,
        video_id=activity.video_id,
        risk_level=activity.risk_level,
        action="allow" if is_released else ("block" if is_blocked else ("pause" if is_paused else "monitor")),
        should_block=is_blocked,
        should_pause=is_paused,
        analysis_status=activity.analysis_status,
        category=latest_alert.category if latest_alert else None,
        confidence=latest_alert.confidence if latest_alert else None,
        explanation=(
            "Released by parent."
            if is_released
            else (
                latest_alert.explanation
                if latest_alert
                else f"Analysis status: {activity.analysis_status}."
            )
        ),
        block_message=FRIENDLY_BLOCK_MESSAGE if is_blocked else None,
        is_released=is_released,
        is_simulated=activity.is_simulated,
    )


from pydantic import BaseModel


class AnalyzeUrlRequest(BaseModel):
    child_id: str
    video_url: str
    video_title: Optional[str] = None


@router.post("/analyze-url")
async def analyze_youtube_url_sync(
    payload: AnalyzeUrlRequest,
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    """Run the real visual + audio AI detection pipeline on a YouTube URL for a child profile."""
    if not settings.AI_ENGINE_ENABLED:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI engine is disabled in configuration.",
        )

    child = verify_parent_owns_child(db, parent, payload.child_id)
    url = payload.video_url.strip()
    if "youtube.com" not in url and "youtu.be" not in url:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only YouTube URLs are supported right now.",
        )

    video_id = url.split("v=")[-1].split("&")[0] if "v=" in url else url.rstrip("/").split("/")[-1]
    activity = VideoActivity(
        child_id=child.id,
        platform="youtube",
        video_id=video_id[:120],
        video_title=(payload.video_title or f"YouTube Video ({video_id[:16]})")[:300],
        video_url=url,
        risk_level="NONE",
        action_taken="monitored",
        analysis_status="analyzing",
        is_simulated=False,
    )
    db.add(activity)
    db.commit()
    db.refresh(activity)

    assessment = await run_video_analysis_for_activity(activity.id)
    db.refresh(activity)
    if assessment is None:
        return {
            "video_activity_id": activity.id,
            "analysis_status": activity.analysis_status,
            "is_simulated": False,
            "message": "Video clip could not be downloaded or analyzed. Check backend logs.",
        }

    return {
        "video_activity_id": activity.id,
        "analysis_status": activity.analysis_status,
        "severity": assessment.severity,
        "category": assessment.category,
        "confidence": assessment.confidence,
        "risk_score": assessment.risk_score,
        "visual_score": assessment.visual_score,
        "audio_score": assessment.audio_score,
        "explanation": assessment.explanation,
        "recommended_action": assessment.recommended_action,
        "should_block": assessment.should_block,
        "is_simulated": False,
    }


@router.get("/activities", response_model=List[VideoActivityResponse])
def list_video_activities(
    child_id: Optional[str] = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    query = (
        db.query(VideoActivity)
        .join(Child, VideoActivity.child_id == Child.id)
        .filter(Child.parent_id == parent.id)
    )
    if child_id:
        verify_parent_owns_child(db, parent, child_id)
        query = query.filter(VideoActivity.child_id == child_id)

    rows = query.order_by(VideoActivity.started_at.desc()).limit(limit).all()
    results = []
    for row in rows:
        item = VideoActivityResponse.model_validate(row)
        item.child_name = row.child.name if row.child else None
        results.append(item)
    return results


@router.get("/health", response_model=SafetyHealthResponse)
def get_parent_safety_health(
    child_id: Optional[str] = Query(default=None),
    parent: Parent = Depends(get_current_parent),
    db: Session = Depends(get_db),
):
    if child_id:
        verify_parent_owns_child(db, parent, child_id)
    return evaluate_safety_health(db, parent_id=parent.id, child_id=child_id)


@router.get("/child-dashboard")
def get_child_dashboard(
    child: Child = Depends(get_current_child_context),
    db: Session = Depends(get_db),
):
    health = evaluate_safety_health(db, child_id=child.id)
    today = date.today()
    today_rows = db.query(ScreenTime).filter(ScreenTime.child_id == child.id, ScreenTime.date == today).all()
    today_minutes = sum(r.minutes_watched for r in today_rows)
    daily_limit = child.settings.daily_screen_time_limit_minutes if child.settings else 90

    recent_activities = (
        db.query(VideoActivity)
        .filter(VideoActivity.child_id == child.id)
        .order_by(VideoActivity.started_at.desc())
        .limit(15)
        .all()
    )
    blocked_history = (
        db.query(SafetyAlert)
        .filter(SafetyAlert.child_id == child.id, SafetyAlert.is_blocked.is_(True))
        .order_by(SafetyAlert.created_at.desc())
        .limit(10)
        .all()
    )

    return {
        "child": {
            "id": child.id,
            "name": child.name,
            "age_group": child.age_group,
            "avatar_color": child.avatar_color,
            "monitoring_enabled": child.monitoring_enabled,
        },
        "health": health.model_dump(),
        "screen_time": {
            "today_minutes": today_minutes,
            "daily_limit_minutes": daily_limit,
            "remaining_minutes": max(0, daily_limit - today_minutes),
        },
        "friendly_block_message": FRIENDLY_BLOCK_MESSAGE,
        "safety_tips": SAFE_TIPS,
        "disclosure_notice": (
            "SentinelKid is active with your parent's permission to help keep your video watching safe. "
            "If a video is paused, your parent gets a note so you can talk about it together."
        ),
        "recent_activities": [
            {
                "id": a.id,
                "platform": a.platform,
                "video_title": a.video_title,
                "risk_level": a.risk_level,
                "action_taken": a.action_taken,
                "started_at": a.started_at,
                "is_simulated": a.is_simulated,
            }
            for a in recent_activities
        ],
        "blocked_history": [
            {
                "id": b.id,
                "video_title": b.video_title,
                "severity": b.severity,
                "friendly_message": FRIENDLY_BLOCK_MESSAGE,
                "status": b.status,
                "is_simulated": b.is_simulated,
                "created_at": b.created_at,
            }
            for b in blocked_history
        ],
    }
