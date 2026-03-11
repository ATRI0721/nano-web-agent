"""Subagent tools: spawn and manage subagents for parallel task execution."""

from typing import Any

from app.ai.tools.base import Tool
from app.application.schema.message import ToolExecutionMessage
from app.core.container import container
from app.core.logger import logger


class SpawnTool(Tool):
    """Spawn a subagent to handle a specific task in parallel."""

    @property
    def name(self) -> str:
        return "spawn_subagent"

    @property
    def description(self) -> str:
        return """派生子代理来并行处理独立任务。当遇到以下情况时使用此工具：
1. 需要同时处理多个独立的任务（如同时查询多个数据源）
2. 需要将复杂任务拆分为多个子任务分别处理
3. 某些任务可能耗时较长，需要异步执行

子代理会独立完成其任务，完成后会将结果摘要自动添加到当前对话中。"""

    @property
    def parameters(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "task": {
                    "type": "string",
                    "description": "子代理需要完成的任务描述，应该清晰明确地说明任务目标"
                },
                "needs_summary": {
                    "type": "boolean",
                    "description": "是否需要将子代理结果摘要添加到当前对话（可选，默认为 true）",
                    "default": True
                }
            },
            "required": ["task"]
        }

    async def execute(
        self,
        execution_message: ToolExecutionMessage,
        task: str,
        needs_summary: bool = True,
    ) -> str:
        """
        Execute subagent spawn.

        Args:
            execution_message: The tool execution message containing context
            task: Task description for the subagent
            needs_summary: Whether to add result summary to parent conversation

        Returns:
            Confirmation message with subagent conversation ID
        """
        try:
            subagent_service = container.subagent_service()
        except KeyError:
            logger.error("SubagentService not found in container")
            return "错误：SubagentService 未找到，无法派生子代理"

        # Get parent conversation ID from execution message
        parent_conversation_id = execution_message.conversation_id
        if not parent_conversation_id:
            return "错误：无法获取父对话 ID，请确保在对话上下文中调用此工具"

        try:
            subagent_conversation_id = await subagent_service.spawn_subagent(
                parent_conversation_id=parent_conversation_id,
                task_description=task,
                needs_summary=needs_summary,
            )

            return f"""已成功派生子代理

子代理对话 ID: {subagent_conversation_id}

子代理将独立处理该任务，完成后结果会自动添加到此对话中。您可以继续处理其他任务或等待子代理完成。"""

        except Exception as e:
            logger.error(f"Failed to spawn subagent: {e}")
            return f"错误：派生子代理失败 - {e}"


class WaitForSubagentTool(Tool):
    """Wait for a specific subagent to complete and retrieve its result."""

    @property
    def name(self) -> str:
        return "wait_for_subagent"

    @property
    def description(self) -> str:
        return """等待指定的子代理完成并获取其执行结果。当需要同步等待某个重要子代理任务完成后再继续时使用此工具。

注意：此工具会阻塞等待，直到子代理完成或超时。"""

    @property
    def parameters(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "subagent_conversation_id": {
                    "type": "string",
                    "description": "要等待的子代理对话 ID"
                },
                "timeout": {
                    "type": "integer",
                    "description": "超时时间（秒），默认为 300 秒（5 分钟）",
                    "default": 300,
                    "minimum": 1,
                    "maximum": 600
                }
            },
            "required": ["subagent_conversation_id"]
        }

    async def execute(
        self,
        execution_message: ToolExecutionMessage,
        subagent_conversation_id: str,
        timeout: int = 300,
    ) -> str:
        """
        Wait for subagent to complete.

        Args:
            execution_message: The tool execution message containing context
            subagent_conversation_id: The subagent conversation ID to wait for
            timeout: Timeout in seconds

        Returns:
            Subagent result summary
        """
        try:
            subagent_service = container.subagent_service()
        except KeyError:
            logger.error("SubagentService not found in container")
            return "错误：SubagentService 未找到，无法等待子代理"

        # Get parent conversation ID from execution message
        parent_conversation_id = execution_message.conversation_id
        if not parent_conversation_id:
            return "错误：无法获取父对话 ID，请确保在对话上下文中调用此工具"

        try:
            result = await subagent_service.wait_for_subagent(
                subagent_conversation_id=subagent_conversation_id,
                parent_conversation_id=parent_conversation_id,
                timeout=float(timeout)
            )

            subagent_id = result["subagent_conversation_id"]
            summary = result["summary"]
            status = result.get("status", "completed")

            return f"""子代理已完成任务

子代理 ID: {subagent_id}
状态: {status}
摘要: {summary}"""

        except TimeoutError:
            return f"错误：等待子代理 {subagent_conversation_id} 超时（超过 {timeout} 秒）"
        except Exception as e:
            logger.error(f"Failed to wait for subagent: {e}")
            return f"错误：等待子代理失败 - {e}"
