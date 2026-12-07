from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field


class ParentRegisterRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(..., min_length=2, max_length=120)
    password: str = Field(..., min_length=8, max_length=128)
    consent_accepted: bool = Field(..., description="Parent must accept monitoring disclosure and privacy terms")


class ParentLoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=128)


class ParentResponse(BaseModel):
    id: str
    email: EmailStr
    full_name: str
    role: str
    consent_accepted: bool
    is_demo_account: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str = "parent"
    parent: ParentResponse


class ChildSessionRequest(BaseModel):
    child_id: str
    pin: Optional[str] = None


class ChildSessionResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str = "child"
    child_id: str
    child_name: str
    age_group: str
