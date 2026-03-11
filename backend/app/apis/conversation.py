from fastapi import APIRouter, Body, HTTPException, status

from app.apis.schemas.conversation_schema import ConversationBase, ConversationCreate, ConversationResponse, ConversationWithMessages, ConversationUpdate
from app.database import crud
from app.core.deps import CurrentConversation, CurrentUser, SessionDep
from app.ai.agents import agent_registry
from app.ai.context.builder.registry import context_builder_registry
from app.ai.repository.agent import agent_repository
from app.ai.repository.context_builder import context_builder_repository

router = APIRouter(tags=["conversations"], prefix="/conversations")

@router.get("/", response_model=list[ConversationResponse])
async def list_conversations(
    current_user: CurrentUser,
):
    """获取用户的所有会话列表"""
    return current_user.conversations


@router.get("/{conversation_id}", response_model=ConversationWithMessages)
async def get_conversation(
    current_conversation: CurrentConversation
):
    """获取会话详情及消息历史"""
    return current_conversation



@router.post("/", response_model=ConversationResponse)
async def create_conversation(
    session: SessionDep,
    current_user: CurrentUser,
    conv_data: ConversationCreate = Body(..., embed=True, alias="conversation")
):
    """
    创建会话

    Args:
        session: 数据库会话
        current_user: 当前认证用户
        conv_data: 会话创建数据，包含 agent_name 和 context_builder_name

    Returns:
        创建的会话信息

    Raises:
        HTTPException: 当 agent 或 context builder 不存在时返回 404
        HTTPException: 当权限不足时返回 403
    """
    # ==================== 验证 agent_name ====================
    # 支持两种格式：
    # 1. 内置 agent: "agent_name"
    # 2. 自定义 agent: "user@example.com:agent_name"
    if ":" in conv_data.agent_name:
        # 使用 rsplit 从右边分割，确保正确处理包含多个冒号的情况
        parts = conv_data.agent_name.rsplit(":", 1)
        user_email = parts[0]
        agent_name = parts[1]
        if user_email != current_user.email:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Agent '{conv_data.agent_name}' does not belong to current user"
            )
        agent = await agent_repository.get_agent(current_user.email, agent_name)
        if not agent:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Agent '{conv_data.agent_name}' not found"
            )
    else:
        if not agent_registry.has(conv_data.agent_name):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Built-in agent '{conv_data.agent_name}' not found"
            )

    # ==================== 验证 context_builder_name ====================
    # 支持两种格式：
    # 1. 内置 context_builder: "builder_name"
    # 2. 自定义 context_builder: "user@example.com:builder_name"
    if ":" in conv_data.context_builder_name:
        # 使用 rsplit 从右边分割，确保正确处理包含多个冒号的情况
        parts = conv_data.context_builder_name.rsplit(":", 1)
        user_email = parts[0]
        builder_name = parts[1]
        if user_email != current_user.email:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Context builder '{conv_data.context_builder_name}' does not belong to current user"
            )
        builder_config = await context_builder_repository.get_context_builder(current_user.email, builder_name)
        if not builder_config:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Context builder '{conv_data.context_builder_name}' not found"
            )
    else:
        if not context_builder_registry.has(conv_data.context_builder_name):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Built-in context builder '{conv_data.context_builder_name}' not found"
            )

    return crud.add_conversation(current_user.id, conv_data, session)


@router.delete("/{conversation_id}")
async def delete_conversation(
    session: SessionDep,
    current_conversation: CurrentConversation
):
    """删除会话"""
    crud.delete_conversation(current_conversation, session)
    return {"detail": "Conversation deleted"}

@router.delete("/")
async def delete_all_conversations(
    session: SessionDep,
    current_user: CurrentUser
):
    """删除用户的所有会话"""
    crud.delete_all_conversations(current_user, session)
    return {"detail": "All conversations deleted"}


@router.patch("/{conversation_id}/title", response_model=ConversationResponse)
async def update_conversation_title(
    session: SessionDep,
    current_conversation: CurrentConversation,
    title_data: ConversationUpdate = Body(..., embed=True, alias="conversation")
):
    """更新对话标题"""
    return crud.update_conversation_title(current_conversation, title_data.title, session)