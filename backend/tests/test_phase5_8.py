import asyncio
import os
from pathlib import Path
import subprocess
import tempfile

import cv2
import imageio_ffmpeg
import numpy as np
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base
from app.core.security import hash_password
from app.models import Child, Detection, Parent, ParentalSettings, SafetyAlert, VideoActivity
from app.services import analysis_pipeline
from app.services.risk_engine import RiskThresholds, SignalEvidence, evaluate_risk
from app.services.video_processor import (
    ClipArtifacts,
    cleanup_clip_artifacts,
    extract_audio_ffmpeg,
    sample_frames_opencv,
)


def test_age_based_filtering_and_risk_scoring():
    visual = [
        SignalEvidence(
            modality="visual",
            category="physical_violence",
            confidence=0.78,
            raw_score=62.0,
            verified=True,
            summary="Fighting patterns observed in sampled frames.",
        )
    ]
    audio = [
        SignalEvidence(
            modality="audio",
            category="abusive_language",
            confidence=0.70,
            raw_score=52.0,
            verified=True,
            summary="Abusive speech detected.",
        )
    ]

    young_res = evaluate_risk(visual, audio, age_group="under_7", sensitivity="high")
    teen_res = evaluate_risk(visual, audio, age_group="17_plus", sensitivity="medium")

    assert young_res.risk_score > teen_res.risk_score
    assert young_res.severity in {"CRITICAL", "EXTREME"}
    assert young_res.should_block is True
    assert young_res.priority == "emergency"
    assert "Under 7" in young_res.explanation
    assert young_res.recommended_action


def test_uncertain_confidence_not_treated_as_certainty():
    uncertain_signal = [
        SignalEvidence(
            modality="visual",
            category="disturbing_visuals",
            confidence=0.32,  # below CONFIDENCE_UNCERTAIN_LOW (0.40)
            raw_score=55.0,
            verified=False,
            summary="Uncertain single-frame visual match.",
        )
    ]
    res = evaluate_risk(uncertain_signal, [], age_group="11_13", sensitivity="medium")
    # Uncertainty guard must prevent aggressive CRITICAL/EXTREME blocking
    assert res.severity in {"LOW", "NONE"}
    assert res.should_block is False


def test_configurable_thresholds_and_high_policy():
    sig = [
        SignalEvidence(
            modality="visual",
            category="dangerous_age_inappropriate",
            confidence=0.80,
            raw_score=55.0,
            verified=True,
        )
    ]
    strict_cfg = RiskThresholds(low_min=15.0, high_min=30.0, critical_min=55.0, extreme_min=85.0)
    res_block = evaluate_risk(sig, [], age_group="11_13", auto_block_high=True, thresholds=strict_cfg)
    assert res_block.severity in {"HIGH", "CRITICAL"}
    assert res_block.should_block is True

    lenient_cfg = RiskThresholds(low_min=25.0, high_min=50.0, critical_min=95.0, extreme_min=99.0)
    res_notify_only = evaluate_risk(
        sig, [], age_group="14_16", sensitivity="low", auto_block_high=False, thresholds=lenient_cfg
    )
    assert res_notify_only.should_block is False


def test_opencv_sampling_and_zero_retention_cleanup():
    tmp_dir = Path(tempfile.mkdtemp(prefix="sk_test_clip_"))
    video_path = tmp_dir / "sample.mp4"

    # Generate a 4-second synthetic MP4 using OpenCV (24 fps, 160x120)
    writer = cv2.VideoWriter(str(video_path), cv2.VideoWriter_fourcc(*"mp4v"), 12.0, (160, 120))
    for i in range(48):
        frame = np.zeros((120, 160, 3), dtype=np.uint8)
        frame[:, :, 0] = (i * 5) % 255
        writer.write(frame)
    writer.release()

    assert video_path.exists()
    frames = sample_frames_opencv(video_path, interval_seconds=1.5, max_frames=10)
    assert len(frames) >= 2

    cleanup_clip_artifacts(tmp_dir)
    assert not tmp_dir.exists()


def test_ffmpeg_audio_extraction_and_cleanup():
    tmp_dir = Path(tempfile.mkdtemp(prefix="sk_ffmpeg_test_"))
    mp4_path = tmp_dir / "tone.mp4"
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

    # Create a 2-second test video with an audio sine tone using bundled FFmpeg
    proc = subprocess.run(
        [
            ffmpeg_exe,
            "-y",
            "-f",
            "lavfi",
            "-i",
            "color=c=navy:s=160x120:d=2",
            "-f",
            "lavfi",
            "-i",
            "sine=frequency=440:duration=2",
            "-shortest",
            str(mp4_path),
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    assert proc.returncode == 0 and mp4_path.exists()

    wav_path = extract_audio_ffmpeg(mp4_path, tmp_dir)
    assert wav_path is not None and wav_path.exists() and wav_path.stat().st_size > 1000

    cleanup_clip_artifacts(tmp_dir)
    assert not tmp_dir.exists()


def test_phase8_pipeline_auto_block_and_alert_creation(monkeypatch):
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    test_url = f"sqlite:///{Path(db_path).as_posix()}"
    engine = create_engine(test_url, connect_args={"check_same_thread": False})
    TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    db = TestingSession()
    parent = Parent(
        email="p8@sentinelkid.org",
        full_name="Phase 8 Parent",
        password_hash=hash_password("Password123!"),
        consent_accepted=True,
    )
    db.add(parent)
    db.flush()
    child = Child(parent_id=parent.id, name="Aarav", age_group="7_10")
    db.add(child)
    db.flush()
    db.add(ParentalSettings(child_id=child.id, age_group="7_10", sensitivity="high"))
    act = VideoActivity(
        child_id=child.id,
        platform="youtube",
        video_id="vid_phase8",
        video_title="Sample Test Video",
        video_url="https://www.youtube.com/watch?v=vid_phase8",
        analysis_status="analyzing",
    )
    db.add(act)
    db.commit()
    act_id = act.id
    db.close()

    tmp_dir = Path(tempfile.mkdtemp(prefix="sk_pipe_"))
    fake_mp4 = tmp_dir / "clip.mp4"
    writer = cv2.VideoWriter(str(fake_mp4), cv2.VideoWriter_fourcc(*"mp4v"), 8.0, (160, 120))
    for _ in range(16):
        writer.write(np.zeros((120, 160, 3), dtype=np.uint8))
    writer.release()

    monkeypatch.setattr(
        analysis_pipeline,
        "download_temporary_clip",
        lambda url, include_audio=True: ClipArtifacts(work_dir=tmp_dir, video_path=fake_mp4, audio_path=None, duration_sec=2.0),
    )
    monkeypatch.setattr(
        analysis_pipeline,
        "extract_audio_ffmpeg",
        lambda vp, wd: None,
    )
    monkeypatch.setattr(
        analysis_pipeline.visual_detector,
        "analyze_frames",
        lambda frames, video_path=None: (
            [
                SignalEvidence(
                    modality="visual",
                    category="physical_violence",
                    confidence=0.89,
                    raw_score=84.0,
                    verified=True,
                    summary="Fighting patterns detected across multiple frames.",
                )
            ],
            {"frames_analyzed": len(frames)},
        ),
    )
    monkeypatch.setattr(
        analysis_pipeline.audio_detector,
        "analyze_audio_file",
        lambda ap: ([], {"segments_count": 0}),
    )

    assessment = asyncio.run(
        analysis_pipeline.run_video_analysis_for_activity(act_id, db_session_factory=TestingSession)
    )
    assert assessment is not None
    assert assessment.severity in {"CRITICAL", "EXTREME"}
    assert assessment.should_block is True

    # Verify temporary clip folder was deleted and DB records were persisted
    assert not tmp_dir.exists()
    db_check = TestingSession()
    updated_act = db_check.query(VideoActivity).filter(VideoActivity.id == act_id).first()
    det = db_check.query(Detection).filter(Detection.video_activity_id == act_id).first()
    alert = db_check.query(SafetyAlert).filter(SafetyAlert.video_activity_id == act_id).first()
    assert updated_act.action_taken == "blocked"
    assert updated_act.analysis_status == "completed"
    assert det is not None and det.is_simulated is False
    assert alert is not None and alert.is_blocked is True and alert.is_simulated is False
    db_check.close()
    engine.dispose()
    if os.path.exists(db_path):
        os.remove(db_path)
