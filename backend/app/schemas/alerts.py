from datetime import datetime
from typing import Dict, List, Literal, Optional
from pydantic import BaseModel, Field


class SafetyAlertResponse(BaseModel):
    id: str
    parent_id: str
    child_id: str
    child_name: Optional[str] = None
    video_activity_id: str
    detection_id: str
    title: str
    video_title: str
    video_url: str
    category: str
    severity: str
    confidence: float
    explanation: str
    action_taken: str
    priority: str
    status: str
    is_blocked: bool
    is_simulated: bool
    created_at: datetime
    reviewed_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class AlertReleaseResponse(BaseModel):
    alert_id: str
    video_activity_id: str
    status: str
    is_blocked: bool
    released_at: datetime
    message: str


class FeedbackCreateRequest(BaseModel):
    verdict: Literal["correct", "false_positive", "needs_review"]
    notes: Optional[str] = Field(None, max_length=1000)


class FeedbackResponse(BaseModel):
    id: str
    alert_id: str
    parent_id: str
    verdict: str
    notes: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class NotificationResponse(BaseModel):
    id: str
    parent_id: str
    alert_id: Optional[str] = None
    child_id: Optional[str] = None
    title: str
    message: str
    severity: str
    channel: str
    sound_type: str
    is_read: bool
    is_simulated: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class SimulatedAlertRequest(BaseModel):
    child_id: str
    video_title: str = Field(default="[SIMULATION] Sample Action Scene Test Clip", max_length=300)
    video_url: str = Field(default="https://www.youtube.com/watch?v=dQw4w9WgXcQ", max_length=1000)
    video_id: str = Field(default="dQw4w9WgXcQ", max_length=120)
    category: str = Field(default="physical_violence", max_length=60)
    severity: Literal["LOW", "HIGH", "CRITICAL", "EXTREME"] = "CRITICAL"
    confidence: float = Field(default=0.84, ge=0.1, le=1.0)


class OverviewResponse(BaseModel):
    total_videos_monitored: int
    total_alerts: int
    high_risk_count: int
    critical_count: int
    extreme_count: int
    unread_alerts_count: int
    today_screen_time_minutes: int
    protection_state: str
    protection_label: str
    ai_engine_status: str
    extension_status: str
    recent_activities: List[dict]
    recent_alerts: List[SafetyAlertResponse]


class AnalyticsSeriesPoint(BaseModel):
    label: str
    value: int


class AnalyticsResponse(BaseModel):
    severity_distribution: List[Dict]
    category_stats: List[Dict]
    weekly_trends: List[Dict]
    screen_time_by_day: List[Dict]
    top_platforms: List[Dict]
    daily_summary: Dict
