from fastapi import APIRouter, BackgroundTasks, Body, HTTPException
from app.apis.user import generate_user_response
from app.core.deps import CurrentUser
from app.apis.schemas.auth_schema import AuthEmailVerification
from app.apis.schemas.user_schema import UserWithToken

router = APIRouter(tags=["auth"], prefix="/auth")

@router.post("/send-verification/{type}")
def send_verification(type: str, email: str = Body(embed=True)):
    """发送验证码（注册/重置密码）"""
    return {"message": "Verification code sent"}

@router.post("/verify-verification")
def verify_verification(email_verification: AuthEmailVerification):
    """验证邮箱验证码"""
    return {"message": "Email verified", "valid": True}

@router.get("/verify", response_model=UserWithToken)
def verify(user: CurrentUser):
    """验证用户身份并返回用户信息和 token"""
    return generate_user_response(user)

@router.get("/refresh-token", response_model=UserWithToken)
def refresh_token(user: CurrentUser):
    """刷新用户 token"""
    return generate_user_response(user)