"""
工具服务 - 执行工具调用并返回结果
"""

import json
import asyncio

from app.ai.tools.registry import tool_registry
from app.core.config import config
from app.application.schema.message import (
    ToolCallItem,
    ToolResultItem,
    ToolResultMessage,
    ToolExecutionMessage,
    BaseMessage,
)
from app.application.interfaces.event_bus import IEventBus
from app.core.logger import logger
from app.core.utils import generate_unique_consumer_name


TOOL_EXEC_STREAM = "tool_exec_stream"
CMD_STREAM = "cmd_stream"


def truncate_tool_result(result: str) -> str:
    """
    截断工具结果以防止超出 token 限制

    Args:
        result: 工具返回的原始结果

    Returns:
        截断后的结果字符串
    """
    max_chars = config.TOOL_RESULT_MAX_CHARS
    tail_chars = config.TOOL_RESULT_TAIL_CHARS
    truncated_msg = "\n\n[... Output truncated due to size limits ...]\n\n"

    # 如果结果长度在限制内，直接返回
    if len(result) <= max_chars:
        return result

    # 截断策略：保留头部和尾部
    head = result[:max_chars - tail_chars - len(truncated_msg)]
    tail = result[-tail_chars:]

    truncated_result = f"{head}{truncated_msg}{tail}"

    logger.warning(
        f"Tool result truncated: original_length={len(result)}, "
        f"truncated_length={len(truncated_result)}"
    )

    return truncated_result


class ToolService:
    """工具服务 - 监听工具执行流并执行工具调用"""

    LONG_RUNNING_TOOLS = {
        "wait_for_subagent",
    }

    LONG_RUNNING_TOOL_TIMEOUTS = {
        "wait_for_subagent": 600.0,
    }

    def __init__(
        self,
        event_bus: IEventBus,
        consumer_name: str | None = None,
        tool_timeout: float = 30.0,
    ):
        """初始化工具服务"""
        self.event_bus = event_bus
        self.tool_registry = tool_registry
        self._running = False
        self.tool_timeout = tool_timeout
        self._background_tasks = set()

        if consumer_name is None:
            consumer_name = generate_unique_consumer_name("tool_service")

        self.consumer_name = consumer_name
        self._consumer = self.event_bus.create_consumer(
            topic=TOOL_EXEC_STREAM,
            name=self.consumer_name,
        )

        logger.info(
            f"ToolService initialized: consumer_name={consumer_name}, "
            f"tool_timeout={tool_timeout}s, "
            f"registry_id={id(tool_registry)}, "
            f"registry_tools={len(tool_registry.tool_names)}"
        )

    async def start(self):
        """启动工具服务"""
        if self._running:
            logger.warning("Tool Service is already running")
            return

        self._running = True
        logger.info("Tool Service started, waiting for tool execution messages...")

        await self._consumer.start(
            handler=self._handle_consumer_message,
            count=1,
            block=1000,
        )

    async def stop(self):
        """停止工具服务"""
        self._running = False
        if self._consumer:
            await self._consumer.stop()
        logger.info("Tool Service stopped")

    async def _handle_consumer_message(
        self,
        message: BaseMessage,
    ):
        """消费者消息处理函数"""
        if isinstance(message, ToolExecutionMessage):
            has_long_running_tool = any(
                tc.name in self.LONG_RUNNING_TOOLS for tc in message.tool_calls
            )

            if has_long_running_tool:
                task = asyncio.create_task(
                    self._process_tool_execution_background(message)
                )
                self._background_tasks.add(task)
                task.add_done_callback(self._background_tasks.discard)
                logger.info(
                    f"[{message.request_id}] Long-running tool detected, "
                    f"processing in background"
                )
            else:
                await self._process_tool_execution(message)
        else:
            logger.debug(f"ToolService ignoring message type: {message.type}")

    async def _process_tool_execution(
        self,
        message: ToolExecutionMessage,
    ):
        """处理工具执行消息"""
        try:
            conversation_id = message.conversation_id
            ai_message_id = message.meta["ai_message_id"]
            tool_calls = message.tool_calls

            logger.info(
                f"[{conversation_id}] Processing {len(tool_calls)} tool calls, "
                f"ai_message_id={ai_message_id}"
            )

            results = await asyncio.gather(
                *[
                    self._execute_single_tool_call(tc, message)
                    for tc in tool_calls
                ],
            )

            logger.info(
                f"[{conversation_id}] Executed {len(tool_calls)} tool calls"
            )

            result_message = ToolResultMessage(
                request_id=message.request_id,
                conversation_id=conversation_id,
                tool_results=results,
                meta=message.meta,
            )

            await self.event_bus.send(CMD_STREAM, result_message)

            logger.info(
                f"[{conversation_id}] Sent tool results to CMD_STREAM: count={len(results)}, "
                f"ai_message_id={ai_message_id}"
            )

        except Exception as e:
            logger.error(
                f"Error processing tool execution for conversation {message.request_id}: {e}",
                exc_info=True
            )

    async def _process_tool_execution_background(
        self,
        message: ToolExecutionMessage,
    ):
        """在后台处理工具执行消息（用于长耗时工具）"""
        try:
            conversation_id = message.conversation_id
            ai_message_id = message.meta["ai_message_id"]
            tool_calls = message.tool_calls

            logger.info(
                f"[{conversation_id}] [Background] Processing {len(tool_calls)} tool calls, "
                f"ai_message_id={ai_message_id}"
            )

            results = await asyncio.gather(
                *[
                    self._execute_single_tool_call(tc, message)
                    for tc in tool_calls
                ],
            )

            logger.info(
                f"[{conversation_id}] [Background] Executed {len(tool_calls)} tool calls"
            )

            result_message = ToolResultMessage(
                request_id=message.request_id,
                conversation_id=conversation_id,
                tool_results=results,
                meta=message.meta,
            )

            await self.event_bus.send(CMD_STREAM, result_message)

            logger.info(
                f"[{conversation_id}] [Background] Sent tool results to CMD_STREAM: count={len(results)}, "
                f"ai_message_id={ai_message_id}"
            )

        except Exception as e:
            logger.error(
                f"[{message.request_id}] [Background] Error processing tool execution: {e}",
                exc_info=True
            )

    async def _execute_single_tool_call(
        self,
        tool_call: ToolCallItem,
        execution_message: ToolExecutionMessage,
    ) -> ToolResultItem:
        """执行单个工具调用"""
        tool_name = tool_call.name
        tool_args_str = tool_call.arguments
        tool_call_id = tool_call.id

        logger.info(f"[{tool_call_id}] Executing tool: {tool_name}")

        try:
            if isinstance(tool_args_str, str):
                tool_args = json.loads(tool_args_str)
            else:
                tool_args = tool_args_str

            if not self.tool_registry.has(tool_name):
                raise ValueError(f"Tool '{tool_name}' not registered")

            timeout = self.LONG_RUNNING_TOOL_TIMEOUTS.get(
                tool_name, self.tool_timeout
            )

            result = await asyncio.wait_for(
                self.tool_registry.execute(tool_name, execution_message, tool_args),
                timeout=timeout,
            )

            logger.info(f"[{tool_call_id}] Tool {tool_name} executed successfully")

            # 对工具结果进行截断处理
            truncated_result = truncate_tool_result(str(result))

            return ToolResultItem(
                tool_call_id=tool_call_id,
                result=truncated_result,
                success=True,
            )

        except asyncio.TimeoutError:
            timeout_used = self.LONG_RUNNING_TOOL_TIMEOUTS.get(
                tool_name, self.tool_timeout
            )
            error_msg = f"Tool execution timeout after {timeout_used}s"
            logger.error(f"[{tool_call_id}] {error_msg}")
            return ToolResultItem(
                tool_call_id=tool_call_id,
                result=error_msg,
                success=False,
            )

        except Exception as e:
            error_msg = f"Tool execution error: {str(e)}"
            logger.error(f"[{tool_call_id}] {error_msg}", exc_info=True)
            return ToolResultItem(
                tool_call_id=tool_call_id,
                result=error_msg,
                success=False,
            )
