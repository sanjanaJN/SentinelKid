"""End-to-end AI analysis orchestrator connecting video_processor, visual_detector, audio_detector, risk_engine, and notifications."""
import asyncio
from datetime import date
import logging
from typing import Optional

from app.core.config import settings
from app.core.constants import FRIENDLY_BLOCK_MESSAGE
from app.core.database import SessionLocal
from app.models import Child, Detection, ParentalSettings, SafetyAlert, ScreenTime, VideoActivity
from app.services.notification_service import dispatch_alert_notification
from app.services.risk_engine import RiskAssessment, evaluate_risk
from app.websocket.manager import manager

try:
    from app.services.audio_detector import audio_detector, detect_explicit_title_signals
    from app.services.video_processor import (
        cleanup_clip_artifacts,
        download_temporary_audio,
        download_temporary_clip,
        extract_audio_ffmpeg,
        sample_frames_opencv,
    )
    from app.services.visual_detector import visual_detector
except ImportError:
    audio_detector = None
    detect_explicit_title_signals = None
    visual_detector = None
    cleanup_clip_artifacts = None
    download_temporary_audio = None
    download_temporary_clip = None
    extract_audio_ffmpeg = None
    sample_frames_opencv = None

logger = logging.getLogger("sentinelkid.pipeline")
# Serialize heavy CPU PyTorch/Whisper stages without ever blocking FastAPI's event loop
_AI_STAGE_LOCK = asyncio.Lock()


async def run_video_analysis_for_activity(video_activity_id: str, db_session_factory=SessionLocal) -> Optional[RiskAssessment]:
    """Download temporary clip, run visual + audio AI, score risk, store results, notify parent, and trigger block."""
    if not settings.AI_ENGINE_ENABLED or visual_detector is None or download_temporary_clip is None:
        logger.info("AI engine disabled or ML deps absent; skipping analysis for video_activity_id=%s", video_activity_id)
        return None

    db = db_session_factory()
    artifacts = None
    try:
        activity = db.query(VideoActivity).filter(VideoActivity.id == video_activity_id).first()
        if not activity:
            return None

        child = db.query(Child).filter(Child.id == activity.child_id).first()
        if not child:
            return None

        settings_row = db.query(ParentalSettings).filter(ParentalSettings.child_id == child.id).first()
        raw_interval = settings_row.frame_sample_interval_seconds if settings_row else settings.DEFAULT_FRAME_SAMPLE_INTERVAL
        max_interval_for_clip = max(1.5, (settings.CLIP_MAX_DURATION_SECONDS + 0.5) / max(1, settings.MAX_FRAMES_PER_VIDEO))
        sample_interval = min(float(raw_interval), max_interval_for_clip)

        activity.analysis_status = "analyzing"
        db.commit()

        logger.info(
            "Starting AI analysis | activity_id=%s child=%s age=%s url=%s",
            activity.id,
            child.name,
            child.age_group,
            activity.video_url,
        )

        # 1. Download short low-res temporary video first (fast <=240p/360p) off the event loop
        artifacts = await asyncio.to_thread(download_temporary_clip, activity.video_url, include_audio=False)
        age_group = settings_row.age_group if settings_row else child.age_group
        sensitivity = settings_row.sensitivity if settings_row else "high"
        restricted = settings_row.restricted_categories if settings_row else []
        allowed = settings_row.allowed_categories if settings_row else []

        err_lower = (artifacts.download_error or "").lower()
        is_age_restricted_gate = any(
            marker in err_lower
            for marker in (
                "sign in to confirm your age",
                "age-restricted",
                "inappropriate for some users",
            )
        )

        if is_age_restricted_gate:
            should_block_gate = age_group != "17_plus" or sensitivity in {"strict", "high"}
            notify_critical = settings_row.notify_on_critical if settings_row else True
            visual_meta = {"age_restricted_gate": True}
            audio_meta = {"skipped": "age_restricted_gate"}
            assessment = RiskAssessment(
                category="dangerous_age_inappropriate",
                confidence=0.94,
                risk_score=86.0 if should_block_gate else 55.0,
                severity="CRITICAL" if should_block_gate else "HIGH",
                visual_score=86.0,
                audio_score=0.0,
                explanation="YouTube flagged this video as 18+ age-restricted (inappropriate for younger viewers); automatically blocked.",
                recommended_action="Block 18+ age-restricted video and alert parent.",
                should_pause=should_block_gate,
                should_block=should_block_gate,
                should_notify=notify_critical,
                priority="emergency" if should_block_gate else "high",
                age_group=age_group,
                model_details={"age_restricted_gate": True},
            )
        elif artifacts.download_error or not artifacts.video_path:
            activity.analysis_status = "unavailable"
            db.commit()
            logger.warning(
                "AI analysis unavailable (clip could not be fetched): activity_id=%s reason=%s",
                activity.id,
                artifacts.download_error,
            )
            return None
        else:
            # Replace lagged YouTube SPA DOM title with authoritative yt-dlp video title when available
            if artifacts.video_title and artifacts.video_title != activity.video_title:
                activity.video_title = artifacts.video_title[:300]
                db.commit()

            title_signals = (
                detect_explicit_title_signals(artifacts.video_title)
                if detect_explicit_title_signals and artifacts.video_title
                else []
            )

            # 2. Sample frames & run visual screening off the event loop (serialized to protect laptop RAM)
            start_offset = 1.5 if (artifacts.duration_sec or 0.0) >= 12.0 else 0.0
            async with _AI_STAGE_LOCK:
                frames = await asyncio.to_thread(
                    sample_frames_opencv,
                    artifacts.video_path,
                    interval_seconds=sample_interval,
                    start_sec=start_offset,
                )
                visual_signals, visual_meta = await asyncio.to_thread(
                    visual_detector.analyze_frames,
                    frames,
                    video_path=artifacts.video_path,
                )

                # Fast-path check: if visual screening + metadata triggers CRITICAL/EXTREME, block immediately!
                pre_assessment = evaluate_risk(
                    visual_signals=visual_signals,
                    audio_signals=title_signals,
                    age_group=age_group,
                    sensitivity=sensitivity,
                    restricted_categories=restricted,
                    allowed_categories=allowed,
                    auto_block_high=settings_row.auto_block_high if settings_row else True,
                    auto_block_low=settings_row.auto_block_low if settings_row else False,
                    notify_on_low=settings_row.notify_on_low if settings_row else False,
                    notify_on_high=settings_row.notify_on_high if settings_row else True,
                    notify_on_critical=settings_row.notify_on_critical if settings_row else True,
                    notify_on_extreme=settings_row.notify_on_extreme if settings_row else True,
                )

                if pre_assessment.should_block and pre_assessment.severity in {"CRITICAL", "EXTREME"}:
                    logger.info("Visual fast-path confirmed %s block; skipping audio stage for speed", pre_assessment.severity)
                    audio_signals, audio_meta = title_signals, {"skipped": "visual_critical_fast_path"}
                    assessment = pre_assessment
                else:
                    # 3. Fetch audio using pre-extracted stream URL & run Whisper + XtremeDistil NLP off the event loop
                    audio_path = artifacts.audio_path or await asyncio.to_thread(
                        download_temporary_audio,
                        activity.video_url,
                        artifacts.work_dir,
                        fallback_video=artifacts.video_path,
                        audio_stream_url=artifacts.audio_stream_url,
                    )
                    audio_signals, audio_meta = await asyncio.to_thread(audio_detector.analyze_audio_file, audio_path)
                    combined_audio = audio_signals + title_signals

                    # 4. Smart multi-modal risk scoring + age-based filtering
                    assessment = evaluate_risk(
                        visual_signals=visual_signals,
                        audio_signals=combined_audio,
                        age_group=age_group,
                        sensitivity=sensitivity,
                        restricted_categories=restricted,
                        allowed_categories=allowed,
                        auto_block_high=settings_row.auto_block_high if settings_row else True,
                        auto_block_low=settings_row.auto_block_low if settings_row else False,
                        notify_on_low=settings_row.notify_on_low if settings_row else False,
                        notify_on_high=settings_row.notify_on_high if settings_row else True,
                        notify_on_critical=settings_row.notify_on_critical if settings_row else True,
                        notify_on_extreme=settings_row.notify_on_extreme if settings_row else True,
                    )

        # 5. Persist results (no raw video/audio saved)
        activity.risk_level = assessment.severity
        activity.analysis_status = "completed"
        if assessment.should_block:
            activity.action_taken = "blocked"
        elif assessment.should_pause:
            activity.action_taken = "paused"
        else:
            activity.action_taken = "monitored"

        logger.info(
            "AI analysis completed | video=%s severity=%s category=%s score=%.1f conf=%.2f block=%s",
            activity.video_id,
            assessment.severity,
            assessment.category,
            assessment.risk_score,
            assessment.confidence,
            assessment.should_block,
        )

        if assessment.severity != "NONE":
            detection = Detection(
                video_activity_id=activity.id,
                child_id=child.id,
                category=assessment.category,
                severity=assessment.severity,
                confidence=assessment.confidence,
                risk_score=assessment.risk_score,
                visual_score=assessment.visual_score,
                audio_score=assessment.audio_score,
                explanation=assessment.explanation,
                recommended_action=assessment.recommended_action,
                model_details={
                    "visual": visual_meta,
                    "audio": audio_meta,
                    "risk": assessment.model_details,
                },
                is_simulated=False,
            )
            db.add(detection)
            db.flush()

            if assessment.should_notify or assessment.should_block:
                action_text = (
                    "Video paused & blocked automatically"
                    if assessment.should_block
                    else "Flagged for parent review"
                )
                alert = SafetyAlert(
                    parent_id=child.parent_id,
                    child_id=child.id,
                    video_activity_id=activity.id,
                    detection_id=detection.id,
                    title=f"{assessment.severity} {assessment.category.replace('_', ' ').title()}",
                    video_title=activity.video_title,
                    video_url=activity.video_url,
                    category=assessment.category,
                    severity=assessment.severity,
                    confidence=assessment.confidence,
                    explanation=assessment.explanation,
                    action_taken=action_text,
                    priority=assessment.priority,
                    status="unread",
                    is_blocked=assessment.should_block,
                    is_simulated=False,
                )
                db.add(alert)

                today = date.today()
                st = (
                    db.query(ScreenTime)
                    .filter(
                        ScreenTime.child_id == child.id,
                        ScreenTime.date == today,
                        ScreenTime.platform == activity.platform,
                    )
                    .first()
                )
                if st:
                    st.alerts_count += 1

                db.commit()
                db.refresh(alert)

                await dispatch_alert_notification(db, alert, child.name)

                if assessment.should_block:
                    await manager.send_to_child(
                        child.id,
                        {
                            "type": "apply_decision",
                            "decision": {
                                "video_activity_id": activity.id,
                                "video_id": activity.video_id,
                                "risk_level": assessment.severity,
                                "action": "block",
                                "should_block": True,
                                "should_pause": True,
                                "category": assessment.category,
                                "confidence": assessment.confidence,
                                "explanation": assessment.explanation,
                                "block_message": FRIENDLY_BLOCK_MESSAGE,
                                "is_released": False,
                                "is_simulated": False,
                            },
                        },
                    )
            else:
                db.commit()
        else:
            db.commit()

        return assessment
    except Exception as exc:
        logger.exception("AI pipeline error for video_activity_id=%s: %s", video_activity_id, exc)
        try:
            act = db.query(VideoActivity).filter(VideoActivity.id == video_activity_id).first()
            if act:
                act.analysis_status = "error"
                db.commit()
        except Exception:
            pass
        return None
    finally:
        if artifacts:
            cleanup_clip_artifacts(artifacts.work_dir)
        db.close()
