from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class UserBase(BaseModel):
    """Base user model"""
    email: EmailStr


class UserCreate(UserBase):
    """User registration model"""
    password: str = Field(..., min_length=6)


class UserLoginCode(BaseModel):
    """User login with verification code"""
    email: EmailStr
    code: str = Field(..., min_length=6, max_length=6)


class UserLoginPassword(BaseModel):
    """User login with password"""
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    """User response model"""
    id: str
    email: EmailStr
    created_at: datetime
    is_active: bool

    class Config:
        from_attributes = True


class UserLoginResponse(BaseModel):
    """User login response with token"""
    id: str
    email: EmailStr
    created_at: datetime
    is_active: bool

    class Config:
        from_attributes = True


class UserWithToken(BaseModel):
    """User with access token"""
    user: UserLoginResponse
    access_token: str