from pydantic import BaseModel, EmailStr, Field


class AuthEmailVerification(BaseModel):
    """Email verification model"""
    email: EmailStr
    code: str = Field(..., min_length=6, max_length=6)


class AuthResetPassword(BaseModel):
    """Password reset model"""
    email: EmailStr
    new_password: str = Field(..., min_length=6)
    code: str = Field(..., min_length=6, max_length=6)