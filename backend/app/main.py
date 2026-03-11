"""Main FastAPI application with Event Bus Architecture."""

import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.application.services.orchestration import MessageOrchestrationService
from app.application.services.agent import AgentService
from app.application.services.tool import ToolService
from app.application.services.subagent import SubagentService
from app.core.config import config
from app.core.logger import logger
from app.core.container import container, initialize_container, shutdown_container
from app.ai.tools.registry import tool_registry


# ============================================================================
# 应用生命周期管理
# ============================================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    应用生命周期管理
    - 启动时：通过 DI 容器初始化所有组件、启动后台服务
    - 关闭时：优雅关闭所有服务和事件总线
    """
    # ==================== 启动阶段 ====================
    logger.info("Starting application...")

    try:
        # 1. 初始化 DI 容器资源（包括 MCP）
        mcp_tool_count = await initialize_container()
        logger.info(f"✓ DI Container initialized (MCP tools: {mcp_tool_count})")

        # 2. 从容器获取服务实例
        agent_service = container.agent_service()
        tool_service = container.tool_service()
        orchestration_service = container.orchestration_service()
        subagent_service = container.subagent_service()
        event_bus = container.event_bus()
        conversation_storage = container.conversation_storage()
        mcp_manager = container.mcp_manager()

        logger.info("✓ All services created from container")

        # 3. 注册 MCP 工具到工具注册表
        if mcp_tool_count > 0:
            try:
                mcp_count = await mcp_manager.register_to_registry(tool_registry)
                if mcp_count > 0:
                    logger.info(f"✓ MCP tools registered: {mcp_count} tools")
                else:
                    logger.info("✓ No MCP tools to register")
            except Exception as e:
                logger.warning(f"⚠ MCP tools registration failed (continuing without MCP): {e}")
        else:
            logger.info("✓ No MCP tools configured")

        # 4. 启动后台服务
        logger.info("Starting background services...")

        # 创建后台任务
        tasks = {
            "Agent Service": asyncio.create_task(agent_service.start()),
            "Tool Service": asyncio.create_task(tool_service.start()),
            "Database Service": asyncio.create_task(orchestration_service.start()),
            "Subagent Service": asyncio.create_task(subagent_service.start()),
        }

        logger.info("✓ All background services started")

    except Exception as e:
        logger.error(f"✗ Error starting services: {e}", exc_info=True)
        raise

    # ==================== 运行阶段 ====================
    yield

    # ==================== 关闭阶段 ====================
    logger.info("Shutting down application...")

    # 1. 取消所有后台任务
    for name, task in tasks.items():
        if not task.done():
            logger.info(f"Cancelling {name}...")
            task.cancel()

    # 2. 等待任务取消完成
    if tasks:
        await asyncio.gather(*tasks.values(), return_exceptions=True)

    # 3. 通过容器关闭所有服务（包括 MCP）
    try:
        await shutdown_container()
        logger.info("✓ All services stopped")
    except Exception as e:
        logger.error(f"✗ Error stopping services: {e}", exc_info=True)

    logger.info("Application shutdown complete")


# ============================================================================
# 创建 FastAPI 应用
# ============================================================================

app = FastAPI(
    title="AI Chat Backend",
    description="FastAPI backend with Event Bus-based AI chat system",
    version="0.2.0",
    lifespan=lifespan,
)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
from app.apis.main import routers
app.include_router(routers, prefix=config.API_V1_STR)


# ============================================================================
# 健康检查端点
# ============================================================================

@app.get("/health")
async def health_check():
    """健康检查端点 - 返回各服务运行状态"""
    agent_service = container.agent_service()
    tool_service = container.tool_service()
    orchestration_service = container.orchestration_service()
    subagent_service = container.subagent_service()
    mcp_manager = container.mcp_manager()

    return {
        "status": "ok",
        "services": {
            "agent": "running" if agent_service and agent_service._running else "stopped",
            "tool": "running" if tool_service and tool_service._running else "stopped",
            "database": "running" if orchestration_service and orchestration_service.running else "stopped",
            "subagent": "running" if subagent_service and subagent_service._running else "stopped",
        },
        "mcp": {
            "tool_count": mcp_manager.tool_count,
            "server_count": mcp_manager.server_count,
        },
        "event_bus": "memory",
    }


@app.get("/")
async def root():
    """根路径 - 返回 API 信息"""
    return {
        "message": "AI Chat Backend API",
        "version": "0.2.0",
        "docs": "/docs",
        "health": "/health",
    }
