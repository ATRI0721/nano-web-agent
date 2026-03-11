"""Agent API: Manages AI agents."""

from fastapi import APIRouter, HTTPException, status

from app.apis.schemas.agent_schema import (
    AgentResponse,
    AgentCreate,
    AgentUpdate,
)
from app.core.deps import CurrentUser
from app.core.logger import logger
from app.ai.agents import agent_registry
from app.ai.repository.agent import agent_repository


router = APIRouter(tags=["agent"], prefix="/agent")

# 内部使用的 Agent，不对外暴露
INTERNAL_AGENT_NAMES = {"subagent"}


@router.get("/list", response_model=list[AgentResponse])
async def list_agents(
    current_user: CurrentUser,
):
    """获取内置 agent 列表"""
    return [info for info in agent_registry.infos if info.get("name") not in INTERNAL_AGENT_NAMES]


@router.get("/builtin/{agent_name}", response_model=AgentResponse)
async def get_builtin_agent(
    agent_name: str,
    current_user: CurrentUser,
):
    """获取内置 agent 详情"""
    # 检查是否为内部 agent
    if agent_name in INTERNAL_AGENT_NAMES:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Agent '{agent_name}' not found"
        )

    agent = agent_registry.get(agent_name)
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Agent '{agent_name}' not found"
        )

    return agent.info


@router.get("/my", response_model=list[AgentResponse])
async def list_my_agents(
    current_user: CurrentUser,
):
    """获取当前用户创建的 agent 列表"""
    agents = await agent_repository.list_agents(current_user.email)
    return [AgentResponse(**agent) for agent in agents]


@router.get("/my/{agent_name}", response_model=AgentResponse)
async def get_my_agent(
    agent_name: str,
    current_user: CurrentUser,
):
    """获取当前用户创建的 agent 详情"""
    agent = await agent_repository.get_agent(current_user.email, agent_name)
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Agent '{agent_name}' not found"
        )
    return AgentResponse(**agent)


@router.post("/my", response_model=AgentResponse, status_code=status.HTTP_201_CREATED)
async def create_agent(
    agent_data: AgentCreate,
    current_user: CurrentUser,
):
    """
    创建新的自定义 agent

    Args:
        agent_data: Agent 创建数据，包含名称、描述、系统提示、工具列表、技能列表
        current_user: 当前认证用户

    Returns:
        创建的 Agent 信息

    Raises:
        HTTPException: 当 Agent 已存在时返回 409，当工具/技能不存在时返回 400
    """
    # ==================== 验证 tool_names 有效性 ====================
    # 导入 tool_registry 进行验证
    from app.ai.tools.registry import tool_registry

    if agent_data.tool_names:
        invalid_tools = [t for t in agent_data.tool_names if not tool_registry.has(t)]
        if invalid_tools:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid tool names: {', '.join(invalid_tools)}"
            )

    # ==================== 验证 skill_names 有效性 ====================
    # 注意：如果项目中没有 skill_registry，可以跳过此验证
    # from app.ai.skills.registry import skill_registry
    # if agent_data.skill_names:
    #     invalid_skills = [s for s in agent_data.skill_names if not skill_registry.has(s)]
    #     if invalid_skills:
    #         raise HTTPException(
    #             status_code=status.HTTP_400_BAD_REQUEST,
    #             detail=f"Invalid skill names: {', '.join(invalid_skills)}"
    #         )

    config = {
        "name": agent_data.name,
        "description": agent_data.description,
        "system_prompt": agent_data.system_prompt,
        "tool_names": agent_data.tool_names,
        "skill_names": agent_data.skill_names,
    }

    # ==================== 检查同名 agent 是否已存在 ====================
    t = await agent_repository.get_agent(current_user.email, agent_data.name)
    if t:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Agent '{agent_data.name}' already exists"
        )

    await agent_repository.save_agent(current_user.email, agent_data.name, config)
    logger.info(f"User '{current_user.email}' created agent '{agent_data.name}'")
    return AgentResponse(**config)


@router.put("/my/{agent_name}", response_model=AgentResponse)
async def update_agent(
    agent_name: str,
    agent_data: AgentUpdate,
    current_user: CurrentUser,
):
    """更新自定义 agent"""
    # 检查 agent 是否存在
    existing = await agent_repository.get_agent(current_user.email, agent_name)
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Agent '{agent_name}' not found"
        )

    # 构建更新后的配置
    config = {
        "name": agent_name,
        "description": agent_data.description if agent_data.description is not None else existing["description"],
        "system_prompt": agent_data.system_prompt if agent_data.system_prompt is not None else existing["system_prompt"],
        "tool_names": agent_data.tool_names if agent_data.tool_names is not None else existing.get("tool_names", []),
        "skill_names": agent_data.skill_names if agent_data.skill_names is not None else existing.get("skill_names", []),
    }

    try:
        await agent_repository.update_agent(current_user.email, agent_name, config)
        logger.info(f"User '{current_user.email}' updated agent '{agent_name}'")
        return AgentResponse(**config)
    except Exception as e:
        logger.error(f"Failed to update agent: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update agent"
        )


@router.delete("/my/{agent_name}")
async def delete_agent(
    agent_name: str,
    current_user: CurrentUser,
):
    """删除自定义 agent"""
    success = await agent_repository.delete_agent(current_user.email, agent_name)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Agent '{agent_name}' not found"
        )

    logger.info(f"User '{current_user.email}' deleted agent '{agent_name}'")
    return {"detail": f"Agent '{agent_name}' deleted"}

