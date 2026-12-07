from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class DeviceCreatePairingRequest(BaseModel):
    child_id: str
    device_name: str = Field(default="Child Chrome Browser", min_length=2, max_length=120)


class DevicePairingCodeResponse(BaseModel):
    device_id: str
    child_id: str
    device_name: str
    pairing_code: str
    expires_at: datetime


class DevicePairExchangeRequest(BaseModel):
    pairing_code: str = Field(..., min_length=4, max_length=16)
    device_name: Optional[str] = Field(None, max_length=120)
    extension_version: Optional[str] = Field(None, max_length=30)


class DevicePairExchangeResponse(BaseModel):
    device_id: str
    child_id: str
    child_name: str
    age_group: str
    device_name: str
    device_token: str
    status: str


class DeviceResponse(BaseModel):
    id: str
    parent_id: str
    child_id: str
    child_name: Optional[str] = None
    device_name: str
    browser: str
    extension_version: Optional[str] = None
    is_paired: bool
    status: str
    last_heartbeat: Optional[datetime] = None
    last_error: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class HeartbeatRequest(BaseModel):
    platform: str = Field(default="youtube", max_length=40)
    extension_version: Optional[str] = Field(None, max_length=30)
    current_url: Optional[str] = Field(None, max_length=500)
    is_playing: bool = False
    watched_delta_seconds: int = Field(default=0, ge=0, le=300)
    current_video_id: Optional[str] = Field(None, max_length=120)
    error_message: Optional[str] = Field(None, max_length=500)


class HeartbeatResponse(BaseModel):
    device_id: str
    child_id: str
    child_name: str
    protection_state: str  # active, limited, offline
    monitoring_enabled: bool
    daily_limit_minutes: int
    today_minutes_watched: int
    screen_time_limit_reached: bool
    active_block_video_id: Optional[str] = None
    active_block_message: Optional[str] = None
    server_time: datetime
