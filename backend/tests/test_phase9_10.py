import os
import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.core.database import Base, get_db
from app.main import app


@pytest.fixture()
def client():
    prev_ai = settings.AI_ENGINE_ENABLED
    settings.AI_ENGINE_ENABLED = False
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    test_url = f"sqlite:///{Path(db_path).as_posix()}"
    engine = create_engine(test_url, connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    settings.AI_ENGINE_ENABLED = prev_ai
    engine.dispose()
    if os.path.exists(db_path):
        os.remove(db_path)


def test_root_and_pdf_safety_report(client):
    root = client.get("/")
    assert root.status_code == 200
    assert root.json()["app"] == "SentinelKid"

    reg = client.post(
        "/api/auth/register",
        json={
            "email": "pdfparent@sentinelkid.org",
            "full_name": "PDF Parent",
            "password": "Password123!",
            "consent_accepted": True,
        },
    )
    assert reg.status_code == 201
    token = reg.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    child_id = client.post(
        "/api/children",
        headers=headers,
        json={"name": "Meera", "age_group": "7_10"},
    ).json()["id"]

    # Create a simulated alert so the report includes incident rows as well
    sim = client.post(
        "/api/alerts/simulate",
        headers=headers,
        json={
            "child_id": child_id,
            "video_id": "pdf123",
            "video_title": "Sample PDF Incident",
            "category": "physical_violence",
            "severity": "HIGH",
            "confidence": 0.77,
        },
    )
    assert sim.status_code == 201

    pdf_resp = client.get(f"/api/alerts/report/pdf?child_id={child_id}", headers=headers)
    assert pdf_resp.status_code == 200
    assert pdf_resp.headers["content-type"] == "application/pdf"
    assert pdf_resp.content.startswith(b"%PDF-")
    assert len(pdf_resp.content) > 1000

    # Other parent cannot request this child's PDF
    other_tok = client.post(
        "/api/auth/register",
        json={
            "email": "otherpdf@sentinelkid.org",
            "full_name": "Other Parent",
            "password": "Password123!",
            "consent_accepted": True,
        },
    ).json()["access_token"]
    forbidden = client.get(
        f"/api/alerts/report/pdf?child_id={child_id}",
        headers={"Authorization": f"Bearer {other_tok}"},
    )
    assert forbidden.status_code == 404


def test_parent_release_clears_duplicates_and_allows_reopen(client):
    reg = client.post(
        "/api/auth/register",
        json={
            "email": "relparent@sentinelkid.org",
            "full_name": "Release Parent",
            "password": "Password123!",
            "consent_accepted": True,
        },
    )
    assert reg.status_code == 201
    headers = {"Authorization": f"Bearer {reg.json()['access_token']}"}
    child_id = client.post(
        "/api/children",
        headers=headers,
        json={"name": "Aarav", "age_group": "7_10"},
    ).json()["id"]

    code = client.post(
        "/api/devices/pairing-code",
        headers=headers,
        json={"child_id": child_id, "device_name": "Chrome Test"},
    ).json()["pairing_code"]
    device_token = client.post(
        "/api/devices/pair",
        json={"pairing_code": code, "extension_version": "0.4.0"},
    ).json()["device_token"]
    dev_headers = {"X-Device-Token": device_token}

    # Simulate two duplicate block alerts for the same video_id
    for _ in range(2):
        sim = client.post(
            "/api/alerts/simulate",
            headers=headers,
            json={
                "child_id": child_id,
                "video_id": "dupRel99",
                "video_title": "Action Fight Clip",
                "category": "physical_violence",
                "severity": "CRITICAL",
                "confidence": 0.91,
            },
        )
        assert sim.status_code == 201
    latest_alert_id = sim.json()["id"]

    # Releasing one alert must clear ALL duplicate blocks for (child_id, video_id)
    rel = client.post(f"/api/alerts/{latest_alert_id}/release", headers=headers)
    assert rel.status_code == 200
    assert rel.json()["is_blocked"] is False

    hb = client.post(
        "/api/devices/heartbeat",
        headers=dev_headers,
        json={"platform": "youtube", "current_video_id": "dupRel99"},
    )
    assert hb.status_code == 200
    assert hb.json()["active_block_video_id"] is None

    dec = client.get("/api/monitoring/decision/dupRel99", headers=dev_headers)
    assert dec.status_code == 200
    assert dec.json()["is_released"] is True
    assert dec.json()["should_block"] is False
    assert dec.json()["should_pause"] is False

    reopen = client.post(
        "/api/monitoring/video-start",
        headers=dev_headers,
        json={
            "platform": "youtube",
            "video_id": "dupRel99",
            "video_title": "Action Fight Clip",
            "video_url": "https://www.youtube.com/watch?v=dupRel99",
        },
    )
    assert reopen.status_code == 200
    reopen_data = reopen.json()
    assert reopen_data["action"] == "allow"
    assert reopen_data["is_released"] is True
    assert reopen_data["should_block"] is False
    assert reopen_data["should_pause"] is False


def test_age_restricted_youtube_video_autoblocker_and_title_safety():
    import asyncio
    from pathlib import Path
    from types import SimpleNamespace
    from unittest.mock import patch

    from app.models import Child, Device, ParentalSettings, Parent, SafetyAlert, VideoActivity
    from app.services import analysis_pipeline
    from app.services.audio_detector import detect_explicit_title_signals
    from app.services.video_processor import ClipArtifacts

    # Safe kid titles must never trigger explicit title cues
    assert detect_explicit_title_signals("Oggy and the Cockroaches - Panic Room (S04E08)") == []
    assert detect_explicit_title_signals("Solar System 101 | National Geographic") == []
    # Explicit profanity / 18+ titles should trigger corroborated signals
    assert len(detect_explicit_title_signals("18+ Uncensored Fight & Fuck Compilation")) >= 2

    # Pipeline should automatically block when YouTube rejects download with 18+ age-restriction
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    engine = create_engine(f"sqlite:///{Path(db_path).as_posix()}", connect_args={"check_same_thread": False})
    SessionTest = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    db = SessionTest()
    parent = Parent(email="agegate@sentinelkid.org", full_name="Age Gate", password_hash="x", consent_accepted=True)
    db.add(parent)
    db.flush()
    child = Child(parent_id=parent.id, name="Aarav", age_group="7_10")
    db.add(child)
    db.flush()
    db.add(ParentalSettings(child_id=child.id, age_group="7_10", sensitivity="high"))
    dev = Device(parent_id=parent.id, child_id=child.id, device_name="Chrome", is_paired=True, device_token_hash="tok-age")
    db.add(dev)
    db.flush()
    act = VideoActivity(
        child_id=child.id,
        device_id=dev.id,
        platform="youtube",
        video_id="uxkr4wS7XqY",
        video_title="YouTube Video (uxkr4wS7XqY)",
        video_url="https://www.youtube.com/watch?v=uxkr4wS7XqY",
    )
    db.add(act)
    db.commit()
    act_id = act.id
    db.close()

    prev_ai = settings.AI_ENGINE_ENABLED
    settings.AI_ENGINE_ENABLED = True
    try:
        gated_art = ClipArtifacts(
            work_dir=Path(tempfile.gettempdir()) / "sk_nonexistent_test",
            video_path=None,
            audio_path=None,
            duration_sec=0.0,
            download_error="ERROR: [youtube] uxkr4wS7XqY: Sign in to confirm your age. This video may be inappropriate for some users.",
        )
        with patch.object(analysis_pipeline, "download_temporary_clip", return_value=gated_art):
            result = asyncio.run(analysis_pipeline.run_video_analysis_for_activity(act_id, db_session_factory=SessionTest))
        assert result is not None
        assert result.severity == "CRITICAL"
        assert result.should_block is True

        db_check = SessionTest()
        refreshed = db_check.query(VideoActivity).filter(VideoActivity.id == act_id).first()
        alert = db_check.query(SafetyAlert).filter(SafetyAlert.video_activity_id == act_id).first()
        assert refreshed.action_taken == "blocked"
        assert refreshed.analysis_status == "completed"
        assert alert is not None and alert.is_blocked is True
        db_check.close()
    finally:
        settings.AI_ENGINE_ENABLED = prev_ai
        engine.dispose()
        if os.path.exists(db_path):
            os.remove(db_path)
