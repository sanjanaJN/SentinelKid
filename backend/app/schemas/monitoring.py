from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class VideoStartRequest(BaseModel):
    platform: str = Field(default="youtube", max_length=40)
    video_id: str = Field(..., min_length=1, max_length=120)
    video_title: str = Field(..., min_length=1, max_length=300)
    video_url: str = Field(..., min_length=4, max_length=1000)
    channel_name: Optional[str] = Field(None, max_length=150)
    duration_seconds: int = Field(default=0, ge=0, le=86400)


class VideoDecisionResponse(BaseModel):
    video_activity_id: str
    video_id: str
    risk_level: str  # NONE, LOW, HIGH, CRITICAL, EXTREME
    action: str  # allow, monitor, pause, block
    should_block: bool
    should_pause: bool
    analysis_status: str
    category: Optional[str] = None
    confidence: Optional[float] = None
    explanation: str
    block_message: Optional[str] = None
    is_released: bool = False
    is_simulated: bool = False


class VideoActivityResponse(BaseModel):
    id: str
    child_id: str
    child_name: Optional[str] = None
    device_id: Optional[str] = None
    platform: str
    video_id: str
    video_title: str
    video_url: str
    channel_name: Optional[str] = None
    duration_seconds: int
    watched_seconds: int
    risk_level: str
    action_taken: str
    analysis_status: str
    is_released: bool
    is_simulated: bool
    started_at: datetime

    model_config = {"from_attributes": True}


class ServiceHealthItem(BaseModel):
    name: str
    status: str  # active, limited, offline
    detail: str


class SafetyHealthResponse(BaseModel):
    protection_state: str  # active (GREEN), limited (YELLOW), offline (RED)
    protection_label: str  # Protection Active / Monitoring Limited / Protection Offline
    backend_status: str
    database_engine: str
    ai_engine_status: str
    ai_engine_enabled: bool
    extension_status: str
    websocket_status: str
    last_heartbeat: Optional[datetime] = None
    connected_devices: int
    total_paired_devices: int
    services: List[ServiceHealthItem]
