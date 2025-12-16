from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime

class UserRegister(BaseModel):
    """Schema para registro de usuario"""
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=100)
    company_name: str = Field(..., min_length=2, max_length=200)
    full_name: Optional[str] = None

class UserLogin(BaseModel):
    """Schema para login"""
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    """Response con tokens"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int

class UserResponse(BaseModel):
    """Schema de usuario público"""
    id: str
    email: str
    company_name: Optional[str]
    full_name: Optional[str]
    plan: str
    is_verified: bool
    created_at: datetime
    
    class Config:
        from_attributes = True
