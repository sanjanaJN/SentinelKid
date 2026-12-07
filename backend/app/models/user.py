from datetime import datetime, timezone
import uuid
from sqlalchemy import Boolean, Column, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import relationship
from app.core.database import Base


def utcnow():
    return datetime.now(timezone.utc)


def gen_uuid():
    return str(uuid.uuid4())


class Parent(Base):
    __tablename__ = "parents"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    email = Column(String(255), unique=True, nullable=False, index=True)
    full_name = Column(String(120), nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default="parent")
    consent_accepted = Column(Boolean, nullable=False, default=False)
    consent_timestamp = Column(DateTime(timezone=True), nullable=True)
    is_demo_account = Column(Boolean, nullable=False, default=False)
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    children = relationship("Child", back_populates="parent", cascade="all, delete-orphan")
    devices = relationship("Device", back_populates="parent", cascade="all, delete-orphan")
    alerts = relationship("SafetyAlert", back_populates="parent", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="parent", cascade="all, delete-orphan")
    feedback_entries = relationship("Feedback", back_populates="parent", cascade="all, delete-orphan")


class Child(Base):
    __tablename__ = "children"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    parent_id = Column(String(36), ForeignKey("parents.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(100), nullable=False)
    age_group = Column(String(20), nullable=False, default="7_10")  # under_7, 7_10, 11_13, 14_16, 17_plus
    avatar_color = Column(String(20), nullable=False, default="amber")
    monitoring_enabled = Column(Boolean, nullable=False, default=True)
    disclosure_acknowledged = Column(Boolean, nullable=False, default=True)
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    parent = relationship("Parent", back_populates="children")
    devices = relationship("Device", back_populates="child", cascade="all, delete-orphan")
    settings = relationship("ParentalSettings", back_populates="child", uselist=False, cascade="all, delete-orphan")
    sessions = relationship("MonitoringSession", back_populates="child", cascade="all, delete-orphan")
    video_activities = relationship("VideoActivity", back_populates="child", cascade="all, delete-orphan")
    detections = relationship("Detection", back_populates="child", cascade="all, delete-orphan")
    alerts = relationship("SafetyAlert", back_populates="child", cascade="all, delete-orphan")
    screen_times = relationship("ScreenTime", back_populates="child", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="child", cascade="all, delete-orphan")


class Device(Base):
    __tablename__ = "devices"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    parent_id = Column(String(36), ForeignKey("parents.id", ondelete="CASCADE"), nullable=False, index=True)
    child_id = Column(String(36), ForeignKey("children.id", ondelete="CASCADE"), nullable=False, index=True)
    device_name = Column(String(120), nullable=False, default="Child Chrome Browser")
    browser = Column(String(40), nullable=False, default="chrome")
    extension_version = Column(String(30), nullable=True)
    pairing_code_hash = Column(String(128), nullable=True, index=True)
    pairing_expires_at = Column(DateTime(timezone=True), nullable=True)
    is_paired = Column(Boolean, nullable=False, default=False)
    device_token_hash = Column(String(128), nullable=True, unique=True, index=True)
    status = Column(String(20), nullable=False, default="unpaired")  # unpaired, online, limited, offline
    last_heartbeat = Column(DateTime(timezone=True), nullable=True)
    last_error = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    parent = relationship("Parent", back_populates="devices")
    child = relationship("Child", back_populates="devices")
    sessions = relationship("MonitoringSession", back_populates="device", cascade="all, delete-orphan")
    video_activities = relationship("VideoActivity", back_populates="device")
