from datetime import datetime
from typing import List, Literal, Optional
from pydantic import BaseModel, Field

AgeGroup = Literal["under_7", "7_10", "11_13", "14_16", "17_plus"]
SensitivityLevel = Literal["low", "medium", "high", "strict"]


class ChildCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    age_group: AgeGroup = "7_10"
    avatar_color: str = Field(default="amber", max_length=20)
    disclosure_acknowledged: bool = True


class ChildUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    age_group: Optional[AgeGroup] = None
    avatar_color: Optional[str] = Field(None, max_length=20)
    monitoring_enabled: Optional[bool] = None
    disclosure_acknowledged: Optional[bool] = None


class ParentalSettingsUpdate(BaseModel):
    monitoring_enabled: Optional[bool] = None
    age_group: Optional[AgeGroup] = None
    sensitivity: Optional[SensitivityLevel] = None
    allowed_categories: Optional[List[str]] = None
    restricted_categories: Optional[List[str]] = None
    daily_screen_time_limit_minutes: Optional[int] = Field(None, ge=10, le=720)
    notify_on_low: Optional[bool] = None
    notify_on_high: Optional[bool] = None
    notify_on_critical: Optional[bool] = None
    notify_on_extreme: Optional[bool] = None
    auto_block_high: Optional[bool] = None
    auto_block_low: Optional[bool] = None
    sound_alerts_enabled: Optional[bool] = None
    browser_notifications_enabled: Optional[bool] = None
    frame_sample_interval_seconds: Optional[int] = Field(None, ge=1, le=30)


class ParentalSettingsResponse(BaseModel):
    id: str
    child_id: str
    monitoring_enabled: bool
    age_group: str
    sensitivity: str
    allowed_categories: List[str]
    restricted_categories: List[str]
    daily_screen_time_limit_minutes: int
    notify_on_low: bool
    notify_on_high: bool
    notify_on_critical: bool
    notify_on_extreme: bool
    auto_block_high: bool
    auto_block_low: bool
    sound_alerts_enabled: bool
    browser_notifications_enabled: bool
    frame_sample_interval_seconds: int
    updated_at: datetime

    model_config = {"from_attributes": True}


class ChildResponse(BaseModel):
    id: str
    parent_id: str
    name: str
    age_group: str
    avatar_color: str
    monitoring_enabled: bool
    disclosure_acknowledged: bool
    is_active: bool
    created_at: datetime
    settings: Optional[ParentalSettingsResponse] = None

    model_config = {"from_attributes": True}
