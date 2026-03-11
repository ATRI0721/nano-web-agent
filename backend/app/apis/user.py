from fastapi import APIRouter, HTTPException

from app.database.crud import add_user, get_user_by_email
import app.database.crud as crud
from app.database.schema import User
from app.core.deps import CurrentUser, SessionDep
from app.apis.schemas.user_schema import (
    UserCreate,
    UserLoginPassword,
    UserLoginCode,
    UserResponse,
    UserLoginResponse,
    UserWithToken,
)
from app.core.security import create_access_token, verify_password
from app.core.logger import logger

router = APIRouter(tags=["user"], prefix="/user")


@router.post("/register", response_model=UserWithToken)
def register(user: UserCreate, session: SessionDep):
    """
    用户注册接口

    Args:
        user: 用户注册信息，包含邮箱和密码
        session: 数据库会话

    Returns:
        带访问令牌的用户信息

    Raises:
        HTTPException: 当邮箱已被注册时返回 409 Conflict
    """
    user_db = add_user(user, session)
    logger.info(f"New user registered: {user_db.email}")
    return generate_user_response(user_db)


@router.post("/login/code", response_model=UserWithToken)
def login_code(user: UserLoginCode, session: SessionDep):
    """
    验证码登录接口

    Args:
        user: 包含邮箱和验证码的登录信息
        session: 数据库会话

    Returns:
        带访问令牌的用户信息

    Raises:
        HTTPException: 当用户不存在时返回 404 Not Found

    Note:
        TODO: 需要实现验证码验证逻辑
        当前版本未验证验证码，存在安全漏洞
    """
    user_db = get_user_by_email(user.email, session)
    if not user_db:
        raise HTTPException(status_code=404, detail="User not found")

    # TODO: 验证验证码
    # 需要从 Redis 或缓存中获取存储的验证码进行比对
    # if not verify_code(user.email, user.code):
    #     raise HTTPException(status_code=401, detail="Invalid verification code")

    logger.info(f"User logged in with code: {user_db.email}")
    return generate_user_response(user_db)


@router.post("/login/password", response_model=UserWithToken)
def login_password(user: UserLoginPassword, session: SessionDep):
    """
    密码登录接口

    Args:
        user: 包含邮箱和密码的登录信息
        session: 数据库会话

    Returns:
        带访问令牌的用户信息

    Raises:
        HTTPException: 当用户不存在时返回 404 Not Found
        HTTPException: 当密码错误时返回 401 Unauthorized
    """
    user_db = get_user_by_email(user.email, session)
    if not user_db:
        raise HTTPException(status_code=404, detail="User not found")
    if not verify_password(user.password, user_db.hashed_password):
        raise HTTPException(
            status_code=401,
            detail="Invalid password",
            headers={"WWW-Authenticate": "Bearer"}
        )
    logger.info(f"User logged in with password: {user_db.email}")
    return generate_user_response(user_db)


@router.delete("/delete")
def delete_user(user: CurrentUser, session: SessionDep):
    """
    删除当前用户接口

    需要 JWT 认证。删除操作会级联删除用户的所有对话记录。

    Args:
        user: 当前已认证用户（通过依赖注入获取）
        session: 数据库会话

    Returns:
        操作结果消息
    """
    user_email = user.email
    crud.delete_user(user, session)
    logger.info(f"User deleted: {user_email}")
    return {"message": "User deleted"}


# ==================== 辅助函数 ====================

def generate_user_response(user: User) -> UserWithToken:
    """
    生成带 token 的用户响应

    Args:
        user: 用户数据库模型

    Returns:
        包含用户信息和访问令牌的响应对象
    """
    user_response = UserLoginResponse.model_validate(user)
    access_token = create_access_token(user_response.id)
    return UserWithToken(user=user_response, access_token=access_token)
