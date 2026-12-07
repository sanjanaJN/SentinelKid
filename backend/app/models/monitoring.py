from datetime import date, datetime, timezone
import uuid
from sqlalchemy import Boolean, Column, Date, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship
from app.core.database import Base


def utcnow():
    return datetime.now(timezone.utc)


def gen_uuid():
    return str(uuid.uuid4())


class MonitoringSession(Base):
    __tablename__ = "monitoring_sessions"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    child_id = Column(String(36), ForeignKey("children.id", ondelete="CASCADE"), nullable=False, index=True)
    device_id = Column(String(36), ForeignKey("devices.id", ondelete="CASCADE"), nullable=False, index=True)
    platform = Column(String(40), nullable=False, default="youtube")
    status = Column(String(20), nullable=False, default="active")  # active, paused, disconnected, ended
    started_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    last_heartbeat = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    ended_at = Column(DateTime(timezone=True), nullable=True)
    error_message = Column(Text, nullable=True)

    child = relationship("Child", back_populates="sessions")
    device = relationship("Device", back_populates="sessions")
    video_activities = relationship("VideoActivity", back_populates="session")


class VideoActivity(Base):
    __tablename__ = "video_activities"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    child_id = Column(String(36), ForeignKey("children.id", ondelete="CASCADE"), nullable=False, index=True)
    device_id = Column(String(36), ForeignKey("devices.id", ondelete="SET NULL"), nullable=True, index=True)
    session_id = Column(String(36), ForeignKey("monitoring_sessions.id", ondelete="SET NULL"), nullable=True)
    platform = Column(String(40), nullable=False, default="youtube")
    video_id = Column(String(120), nullable=False, index=True)
    video_title = Column(String(300), nullable=False)
    video_url = Column(Text, nullable=False)
    channel_name = Column(String(150), nullable=True)
    duration_seconds = Column(Integer, nullable=False, default=0)
    watched_seconds = Column(Integer, nullable=False, default=0)
    risk_level = Column(String(20), nullable=False, default="NONE")  # NONE, LOW, HIGH, CRITICAL, EXTREME
    action_taken = Column(String(30), nullable=False, default="monitored")  # monitored, allowed, paused, blocked, released
    analysis_status = Column(String(30), nullable=False, default="pending")  # pending, analyzing, completed, unavailable, simulated
    is_released = Column(Boolean, nullable=False, default=False)
    released_by_parent_id = Column(String(36), ForeignKey("parents.id", ondelete="SET NULL"), nullable=True)
    released_at = Column(DateTime(timezone=True), nullable=True)
    is_simulated = Column(Boolean, nullable=False, default=False)
    started_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, index=True)
    ended_at = Column(DateTime(timezone=True), nullable=True)

    child = relationship("Child", back_populates="video_activities")
    device = relationship("Device", back_populates="video_activities")
    session = relationship("MonitoringSession", back_populates="video_activities")
    detections = relationship("Detection", back_populates="video_activity", cascade="all, delete-orphan")
    alerts = relationship("SafetyAlert", back_populates="video_activity", cascade="all, delete-orphan")


class ScreenTime(Base):
    __tablename__ = "screen_times"
    __table_args__ = (
        UniqueConstraint("child_id", "date", "platform", name="uq_screen_time_child_date_platform"),
    )

    id = Column(String(36), primary_key=True, default=gen_uuid)
    child_id = Column(String(36), ForeignKey("children.id", ondelete="CASCADE"), nullable=False, index=True)
    date = Column(Date, nullable=False, default=date.today, index=True)
    platform = Column(String(40), nullable=False, default="youtube")
    minutes_watched = Column(Integer, nullable=False, default=0)
    videos_count = Column(Integer, nullable=False, default=0)
    alerts_count = Column(Integer, nullable=False, default=0)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    child = relationship("Child", back_populates="screen_times")
