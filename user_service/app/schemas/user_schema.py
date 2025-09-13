from pydantic import BaseModel, EmailStr, Field
from uuid import UUID
from datetime import datetime
from typing import Optional
from typing import Dict, Any

# ---------- Request Schemas ----------

class UserCreateRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=6)

class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str

class UserUpdatePreferencesRequest(BaseModel):
    preferences: Dict[str, Any] = Field(
        ...,
        json_schema_extra={"example": {"category": "electronics", "language": "en"}}
    )

# ---------- Response Schemas ----------

class UserResponse(BaseModel):
    id: UUID
    name: str
    email: EmailStr
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes=True

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
