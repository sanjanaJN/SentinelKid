from datetime import datetime, timezone
import uuid
from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import relationship
from app.core.database import Base


def utcnow():
    return datetime.now(timezone.utc)


def gen_uuid():
    return str(uuid.uuid4())


DEFAULT_ALLOWED_CATEGORIES = [
    "educational",
    "science",
    "arts_crafts",
    "music",
    "sports",
    "coding",
]

DEFAULT_RESTRICTED_CATEGORIES = [
    "adult_nsfw",
    "physical_violence",
    "blood_graphic",
    "weapons_violence",
    "disturbing_visuals",
    "dangerous_age_inappropriate",
    "abusive_language",
    "threatening_language",
]


class Detection(Base):
    __tablename__ = "detections"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    video_activity_id = Column(String(36), ForeignKey("video_activities.id", ondelete="CASCADE"), nullable=False, index=True)
    child_id = Column(String(36), ForeignKey("children.id", ondelete="CASCADE"), nullable=False, index=True)
    category = Column(String(60), nullable=False, index=True)
    severity = Column(String(20), nullable=False, index=True)  # LOW, HIGH, CRITICAL, EXTREME
    confidence = Column(Float, nullable=False, default=0.0)
    risk_score = Column(Float, nullable=False, default=0.0)
    visual_score = Column(Float, nullable=True)
    audio_score = Column(Float, nullable=True)
    explanation = Column(Text, nullable=False)
    recommended_action = Column(String(120), nullable=False)
    model_details = Column(JSON, nullable=True)
    is_simulated = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, index=True)

    video_activity = relationship("VideoActivity", back_populates="detections")
    child = relationship("Child", back_populates="detections")
    alerts = relationship("SafetyAlert", back_populates="detection", cascade="all, delete-orphan")


class SafetyAlert(Base):
    __tablename__ = "safety_alerts"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    parent_id = Column(String(36), ForeignKey("parents.id", ondelete="CASCADE"), nullable=False, index=True)
    child_id = Column(String(36), ForeignKey("children.id", ondelete="CASCADE"), nullable=False, index=True)
    video_activity_id = Column(String(36), ForeignKey("video_activities.id", ondelete="CASCADE"), nullable=False, index=True)
    detection_id = Column(String(36), ForeignKey("detections.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    video_title = Column(String(300), nullable=False)
    video_url = Column(Text, nullable=False)
    category = Column(String(60), nullable=False)
    severity = Column(String(20), nullable=False, index=True)  # LOW, HIGH, CRITICAL, EXTREME
    confidence = Column(Float, nullable=False, default=0.0)
    explanation = Column(Text, nullable=False)
    action_taken = Column(String(80), nullable=False)
    priority = Column(String(20), nullable=False, default="normal")  # normal, high, emergency
    status = Column(String(20), nullable=False, default="unread", index=True)  # unread, reviewed, released, dismissed
    is_blocked = Column(Boolean, nullable=False, default=False)
    is_simulated = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, index=True)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)

    parent = relationship("Parent", back_populates="alerts")
    child = relationship("Child", back_populates="alerts")
    video_activity = relationship("VideoActivity", back_populates="alerts")
    detection = relationship("Detection", back_populates="alerts")
    feedback_entries = relationship("Feedback", back_populates="alert", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="alert")


class ParentalSettings(Base):
    __tablename__ = "parental_settings"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    child_id = Column(String(36), ForeignKey("children.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    monitoring_enabled = Column(Boolean, nullable=False, default=True)
    age_group = Column(String(20), nullable=False, default="7_10")
    sensitivity = Column(String(20), nullable=False, default="high")  # low, medium, high, strict
    allowed_categories = Column(JSON, nullable=False, default=lambda: list(DEFAULT_ALLOWED_CATEGORIES))
    restricted_categories = Column(JSON, nullable=False, default=lambda: list(DEFAULT_RESTRICTED_CATEGORIES))
    daily_screen_time_limit_minutes = Column(Integer, nullable=False, default=90)
    notify_on_low = Column(Boolean, nullable=False, default=False)
    notify_on_high = Column(Boolean, nullable=False, default=True)
    notify_on_critical = Column(Boolean, nullable=False, default=True)
    notify_on_extreme = Column(Boolean, nullable=False, default=True)
    auto_block_high = Column(Boolean, nullable=False, default=True)
    auto_block_low = Column(Boolean, nullable=False, default=False)
    sound_alerts_enabled = Column(Boolean, nullable=False, default=True)
    browser_notifications_enabled = Column(Boolean, nullable=False, default=True)
    frame_sample_interval_seconds = Column(Integer, nullable=False, default=5)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    child = relationship("Child", back_populates="settings")


class Feedback(Base):
    __tablename__ = "feedback"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    alert_id = Column(String(36), ForeignKey("safety_alerts.id", ondelete="CASCADE"), nullable=False, index=True)
    parent_id = Column(String(36), ForeignKey("parents.id", ondelete="CASCADE"), nullable=False, index=True)
    verdict = Column(String(30), nullable=False)  # correct, false_positive, needs_review
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)

    alert = relationship("SafetyAlert", back_populates="feedback_entries")
    parent = relationship("Parent", back_populates="feedback_entries")


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    parent_id = Column(String(36), ForeignKey("parents.id", ondelete="CASCADE"), nullable=False, index=True)
    alert_id = Column(String(36), ForeignKey("safety_alerts.id", ondelete="SET NULL"), nullable=True, index=True)
    child_id = Column(String(36), ForeignKey("children.id", ondelete="SET NULL"), nullable=True)
    title = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)
    severity = Column(String(20), nullable=False, default="INFO")  # INFO, LOW, HIGH, CRITICAL, EXTREME
    channel = Column(String(30), nullable=False, default="websocket")  # websocket, browser, system
    sound_type = Column(String(20), nullable=False, default="none")  # none, high, critical, extreme
    is_read = Column(Boolean, nullable=False, default=False, index=True)
    is_simulated = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, index=True)

    parent = relationship("Parent", back_populates="notifications")
    alert = relationship("SafetyAlert", back_populates="notifications")
    child = relationship("Child", back_populates="notifications")
