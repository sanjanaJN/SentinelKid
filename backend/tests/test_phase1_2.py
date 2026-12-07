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


def test_health_endpoint(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert data["ai_engine_enabled"] is False


def test_parent_register_login_child_device_flow(client):
    # Registration requires consent
    bad_reg = client.post(
        "/api/auth/register",
        json={
            "email": "noconsent@example.com",
            "full_name": "Test Parent",
            "password": "Password123!",
            "consent_accepted": False,
        },
    )
    assert bad_reg.status_code == 400

    # Valid registration
    reg = client.post(
        "/api/auth/register",
        json={
            "email": "parent1@example.com",
            "full_name": "Maya Parent",
            "password": "Password123!",
            "consent_accepted": True,
        },
    )
    assert reg.status_code == 201
    token = reg.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Login
    login = client.post(
        "/api/auth/login",
        json={"email": "parent1@example.com", "password": "Password123!"},
    )
    assert login.status_code == 200

    # Create child profile
    child_resp = client.post(
        "/api/children",
        headers=headers,
        json={"name": "Rohan", "age_group": "7_10", "avatar_color": "amber"},
    )
    assert child_resp.status_code == 201
    child_id = child_resp.json()["id"]

    # Update parental settings
    settings_resp = client.put(
        f"/api/children/{child_id}/settings",
        headers=headers,
        json={"daily_screen_time_limit_minutes": 60, "sensitivity": "strict"},
    )
    assert settings_resp.status_code == 200
    assert settings_resp.json()["daily_screen_time_limit_minutes"] == 60

    # Generate one-time pairing code & exchange from extension
    code_resp = client.post(
        "/api/devices/pairing-code",
        headers=headers,
        json={"child_id": child_id, "device_name": "Living Room Chromebook"},
    )
    assert code_resp.status_code == 201
    pairing_code = code_resp.json()["pairing_code"]

    pair_resp = client.post(
        "/api/devices/pair",
        json={"pairing_code": pairing_code, "extension_version": "0.4.0"},
    )
    assert pair_resp.status_code == 200
    device_token = pair_resp.json()["device_token"]
    dev_headers = {"X-Device-Token": device_token}

    # Re-using the one-time pairing code must fail
    reuse_resp = client.post("/api/devices/pair", json={"pairing_code": pairing_code})
    assert reuse_resp.status_code == 404

    # Heartbeat & health check (AI disabled -> limited, NOT green)
    hb = client.post(
        "/api/devices/heartbeat",
        headers=dev_headers,
        json={"platform": "youtube", "is_playing": True, "watched_delta_seconds": 30},
    )
    assert hb.status_code == 200
    assert hb.json()["protection_state"] == "limited"

    # Report video start
    vid = client.post(
        "/api/monitoring/video-start",
        headers=dev_headers,
        json={
            "platform": "youtube",
            "video_id": "abc123xyz",
            "video_title": "Science Experiments for Kids",
            "video_url": "https://www.youtube.com/watch?v=abc123xyz",
            "duration_seconds": 320,
        },
    )
    assert vid.status_code == 200
    assert vid.json()["should_block"] is False

    # Simulated alert + WebSocket + release + feedback
    with client.websocket_connect(f"/ws/parent?token={token}") as ws:
        connected_msg = ws.receive_json()
        assert connected_msg["type"] == "connected"

        sim = client.post(
            "/api/alerts/simulate",
            headers=headers,
            json={
                "child_id": child_id,
                "video_id": "abc123xyz",
                "video_title": "Test Video",
                "category": "physical_violence",
                "severity": "CRITICAL",
                "confidence": 0.88,
            },
        )
        assert sim.status_code == 201
        alert_data = sim.json()
        assert alert_data["is_simulated"] is True
        assert alert_data["is_blocked"] is True

        ws_msg = ws.receive_json()
        assert ws_msg["type"] == "safety_alert"
        assert ws_msg["is_simulated"] is True

    # Heartbeat confirms active block on that video
    hb_blocked = client.post(
        "/api/devices/heartbeat",
        headers=dev_headers,
        json={"platform": "youtube", "current_video_id": "abc123xyz"},
    )
    assert hb_blocked.json()["active_block_video_id"] == "abc123xyz"

    # Submit feedback (no auto-retraining)
    fb = client.post(
        f"/api/alerts/{alert_data['id']}/feedback",
        headers=headers,
        json={"verdict": "false_positive", "notes": "Movie trailer"},
    )
    assert fb.status_code == 201

    # Parent releases video
    rel = client.post(f"/api/alerts/{alert_data['id']}/release", headers=headers)
    assert rel.status_code == 200
    assert rel.json()["is_blocked"] is False

    # Heartbeat confirms block is cleared
    hb_released = client.post(
        "/api/devices/heartbeat",
        headers=dev_headers,
        json={"platform": "youtube", "current_video_id": "abc123xyz"},
    )
    assert hb_released.json()["active_block_video_id"] is None


def test_parent_authorization_isolation(client):
    p1 = client.post(
        "/api/auth/register",
        json={"email": "a@example.com", "full_name": "Parent A", "password": "Password123!", "consent_accepted": True},
    ).json()["access_token"]
    p2 = client.post(
        "/api/auth/register",
        json={"email": "b@example.com", "full_name": "Parent B", "password": "Password123!", "consent_accepted": True},
    ).json()["access_token"]

    child_id = client.post(
        "/api/children",
        headers={"Authorization": f"Bearer {p1}"},
        json={"name": "Child A", "age_group": "7_10"},
    ).json()["id"]

    # Parent B must get 404 accessing Parent A's child
    forbidden = client.get(f"/api/children/{child_id}", headers={"Authorization": f"Bearer {p2}"})
    assert forbidden.status_code == 404
