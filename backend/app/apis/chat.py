"""Chat API: Handles user requests and streams responses via Event Bus."""

import asyncio
import json
from typing import AsyncGenerator, Optional, Dict, Any

from fastapi import APIRouter, Body
from fastapi.responses import StreamingResponse

from app.application.schema.message import (
    UserInputMessage,
    AIChunkMessage,
    ToolCallMessage,
    ToolResultMessage,
    FinishMessage,
    ErrorMessage,
    AgentTaskMessage,
)
from app.core.deps import CurrentConversation, CurrentUser, EventBusDep
from app.core.utils import generate_uuid
from app.core.logger import logger

router = APIRouter(tags=["chat"], prefix="/chat")


# ==================== Stream响应格式化 ====================


def format_sse_event(data: dict) -> str:
    """
    格式化为Server-Sent Events格式

    Args:
        data: 要发送的数据字典

    Returns:
        SSE格式的字符串
    """
    return f"data: {json.dumps(data, ensure_ascii=False)}\n\n"


# ==================== 核心聊天API ====================


@router.post("/completions")
async def chat_completions(
    conversation: CurrentConversation,
    event_bus: EventBusDep,
    current_user: CurrentUser,
    message_content: str = Body(..., embed=True),
    attachments: Optional[list[str]] = Body(None, embed=True, description="附件文件ID列表"),
):
    """
    聊天补全API - 基于事件总线的流式响应

    新架构流程：
    1. API 层生成全局唯一的 MessageID (UUID)
    2. 将用户请求封装为 UserInput 发布到事件总线
    3. API 层监听事件总线，根据 ConversationID 过滤消息并实时推送给前端

    返回格式（Server-Sent Events）：
    - {"type": "init", "user_message_id": "...", "conversation_id": "..."}
    - {"type": "start", "ai_message_id": "...", "conversation_id": "..."}
    - {"type": "message", "content": "...", "ai_message_id": "..."}
    - {"type": "tool_call", "tool_calls": [{"id": "...", "name": "...", "arguments": {...}}], "ai_message_id": "..."}
    - {"type": "tool_result", "tool_results": [{"id": "...", "result": "...", "success": true/false}]}
    - {"type": "done"}
    - {"type": "error", "message": "..."}

    Args:
        conversation: 当前会话对象
        event_bus: 事件总线实例
        current_user: 当前认证用户
        message_content: 用户消息内容
        attachments: 附件文件ID列表（可选）

    Returns:
        Server-Sent Events 流式响应
    """
    conversation_id = conversation.id

    # 解析 meta 字段，添加异常处理
    try:
        meta: Dict[str, Any] = json.loads(conversation.meta)
        if not isinstance(meta, dict):
            logger.warning(f"[{conversation_id}] meta is not a dict, reset to empty")
            meta = {}
    except (json.JSONDecodeError, TypeError) as e:
        logger.warning(f"[{conversation_id}] Failed to parse meta JSON: {e}, using empty dict")
        meta = {}

    user_message_id = generate_uuid()
    meta["agent_name"] = conversation.agent_name
    meta["context_builder_name"] = conversation.context_builder_name

    # 注入服务器提供的参数
    # user_email 由服务器注入，客户端不应提供
    meta["user_email"] = current_user.email

    # 添加附件列表（如果提供）
    if attachments:
        meta["attachments"] = attachments[:3]  # 限制最多3个附件
        logger.info(f"[{conversation_id}] User attached {len(attachments)} file(s)")

    logger.info(f"[{conversation_id}] New chat request for conversation {conversation_id}")

    # 异步生成响应
    async def stream_response() -> AsyncGenerator[str, None]:
        try:
            # 1. 发送初始化事件
            yield format_sse_event({
                "type": "init",
                "conversation_id": conversation_id,
                "user_message_id": user_message_id,
            })

            # 2. 将用户消息发布到事件总线
            user_message = UserInputMessage(
                request_id=user_message_id,
                conversation_id=conversation_id,
                content=message_content,
                meta=meta,
                user_message_id=user_message_id,
            )
            await event_bus.send("cmd_stream", user_message)

            logger.debug(f"[{conversation_id}] Published user message to event bus")

            # 3. 从事件总线监听响应消息
            # 所有需要推送给前端的消息都会通过 resp_stream:{conversation_id} 发布
            finished = False
            current_ai_message_id: Optional[str] = None

            while not finished:
                try:
                    # 使用 asyncio.wait_for 添加超时机制
                    # 增加超时时间到 7 秒，避免在高负载时超时
                    messages = await asyncio.wait_for(
                        event_bus.read(
                            topic=f"resp_stream:{conversation_id}",
                            consumer=f"temp_{conversation_id}",
                            count=1,
                            block=5000,
                        ),
                        timeout=7.0  # 增加超时到 7 秒
                    )

                    # 没有新消息则继续等待
                    if not messages:
                        continue

                    # 获取消息
                    message = messages[0].message

                    # 分发到不同的处理逻辑（所有前端需要的消息类型）
                    if isinstance(message, AIChunkMessage):
                        # 发送内容块给前端，附带 ai_message_id
                        yield format_sse_event({
                            "type": "message",
                            "content": message.content or "",
                            "ai_message_id": current_ai_message_id or "",
                            "done": False,
                        })

                    elif isinstance(message, ToolCallMessage):
                        # 发送工具调用事件给前端，附带 ai_message_id
                        # 添加异常处理防止 JSON 解析失败
                        parsed_tool_calls = []
                        for tc in message.tool_calls:
                            try:
                                # 解析工具参数
                                if isinstance(tc.arguments, str):
                                    args = json.loads(tc.arguments)
                                else:
                                    args = tc.arguments
                            except json.JSONDecodeError as e:
                                logger.warning(f"[{conversation_id}] Invalid tool arguments: {e}")
                                args = {}

                            parsed_tool_calls.append({
                                "id": tc.id,
                                "name": tc.name,
                                "arguments": args,
                            })

                        yield format_sse_event({
                            "type": "tool_call",
                            "tool_calls": parsed_tool_calls,
                            "ai_message_id": current_ai_message_id or "",
                            "done": False,
                        })

                    elif isinstance(message, ToolResultMessage):
                        # 发送工具结果事件给前端
                        parsed_tool_results = [
                            {
                                "id": tr.tool_call_id,
                                "result": tr.result,
                                "success": tr.success,
                            }
                            for tr in message.tool_results
                        ]

                        yield format_sse_event({
                            "type": "tool_result",
                            "tool_results": parsed_tool_results,
                            "done": False,
                        })

                    elif isinstance(message, FinishMessage):
                        finished = True
                        yield format_sse_event({
                            "type": "done",
                            "content": "",
                        })

                    elif isinstance(message, ErrorMessage):
                        # 处理错误
                        yield format_sse_event({
                            "type": "error",
                            "message": message.error_message,
                        })
                        finished = True

                    elif isinstance(message, AgentTaskMessage):
                        # 更新当前 AI 消息 ID
                        # 添加类型检查防止 meta 不是字典
                        if isinstance(message.meta, dict):
                            current_ai_message_id = message.meta.get("ai_message_id")
                        else:
                            current_ai_message_id = None

                        yield format_sse_event({
                            "type": "start",
                            "ai_message_id": current_ai_message_id or "",
                            "conversation_id": conversation_id,
                        })
                        logger.debug(f"[{conversation_id}] Updated ai_message_id: {current_ai_message_id}")

                except asyncio.TimeoutError:
                    # 超时继续监听
                    continue
                except Exception as e:
                    logger.error(f"[{conversation_id}] Error streaming response: {e}", exc_info=True)
                    yield format_sse_event({
                        "type": "error",
                        "message": f"Streaming error: {str(e)}",
                    })
                    finished = True
                    break

            logger.info(f"[{conversation_id}] Chat request completed")

        except Exception as e:
            logger.error(f"[{conversation_id}] Fatal error in stream_response: {e}", exc_info=True)
            yield format_sse_event({
                "type": "error",
                "message": f"Internal error: {str(e)}",
            })

    return StreamingResponse(
        stream_response(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
