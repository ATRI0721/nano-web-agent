"""OpenAI-compatible LLM client."""

import asyncio
import json
import logging
from typing import Any, AsyncGenerator
from openai import AsyncOpenAI
from app.core.config import config
from app.ai.llm.base import BaseLLM
from app.ai.schema import AgentResponse, ToolCall

logger = logging.getLogger(__name__)

class OpenAILLM(BaseLLM):
    """
    OpenAI-compatible LLM client.

    Works with any OpenAI-compatible API (OpenAI, Azure, local models, etc.).
    """

    def __init__(
        self,
        api_key: str,
        base_url: str,
        model: str,
        timeout: float = 60.0,
    ):
        """
        Initialize OpenAI LLM client.

        Args:
            api_key: API key for authentication.
            base_url: Base URL of the LLM API.
            model: Model name/identifier.
            timeout: Request timeout in seconds.
        """
        self.client = AsyncOpenAI(
            base_url=base_url,
            api_key=api_key,
            timeout=timeout,
        )
        self.model = model

    async def chat(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
        **kwargs: Any,
    ) -> AsyncGenerator[AgentResponse, None]:
        """调用 OpenAI Chat API 进行对话

        Args:
            messages: 消息列表
            tools: 可用工具列表
            **kwargs: 其他参数

        Yields:
            AgentResponse: 流式响应

        Raises:
            ValueError: messages 为空或格式错误
            RuntimeError: API 调用失败
        """
        # 验证 messages 参数
        if not messages or not isinstance(messages, list):
            raise ValueError("Messages must be a non-empty list")

        # 验证消息格式
        for i, msg in enumerate(messages):
            if not isinstance(msg, dict) or 'role' not in msg or 'content' not in msg:
                raise ValueError(f"Message at index {i} must be a dict with 'role' and 'content'")

        # 重试机制：最多3次，指数退避
        max_retries = 3
        response = None

        for attempt in range(max_retries):
            try:
                response = await self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    tools=tools,
                    stream=True,
                )
                break  # 成功则跳出重试循环
            except Exception as e:
                # 最后一次尝试失败，抛出异常
                if attempt == max_retries - 1:
                    error_msg = str(e)
                    # 提取错误详情
                    if hasattr(e, 'status_code'):
                        error_msg = f"OpenAI API error ({e.status_code}): {error_msg}"
                    raise RuntimeError(f"LLM call failed after {max_retries} attempts: {error_msg}") from e

                # 指数退避：等待 2^attempt 秒
                wait_time = 2 ** attempt
                logger.warning(f"LLM call failed (attempt {attempt + 1}/{max_retries}), retrying in {wait_time}s: {str(e)}")
                await asyncio.sleep(wait_time)

        tool_calls_buffer = {}
        try:
            async for chunk in response:
                if not chunk.choices:
                    continue
                delta = chunk.choices[0].delta
                # 收集文本内容
                if hasattr(delta, 'content') and delta.content:
                    yield AgentResponse(
                        type='text',
                        content=delta.content,
                    )
                # 收集工具调用
                if hasattr(delta, 'tool_calls') and delta.tool_calls:
                    for tool_call in delta.tool_calls:
                        idx = tool_call.index
                        if idx not in tool_calls_buffer:
                            tool_calls_buffer[idx] = {
                                'id': tool_call.id,
                                'type': tool_call.type,
                                'function': {
                                    'name': tool_call.function.name,
                                    'arguments': ''
                                }
                            }
                        else:
                            if tool_call.function.arguments:
                                tool_calls_buffer[idx]['function']['arguments'] += tool_call.function.arguments

        except Exception as e:
            # 处理流式错误
            raise RuntimeError(f"LLM streaming error: {str(e)}") from e

        # 处理工具调用，添加安全的 JSON 解析
        if tool_calls_buffer:
            tool_calls = []
            for tc in tool_calls_buffer.values():
                try:
                    # 安全的 JSON 解析
                    args = {}
                    if tc['function']['arguments']:
                        try:
                            args = json.loads(tc['function']['arguments'])
                        except json.JSONDecodeError as e:
                            logger.error(f"JSON parse error for tool {tc['function'].get('name', 'unknown')}: {e}")
                            # 使用空字典作为默认值，继续处理
                            args = {}

                    tool_calls.append(ToolCall(
                        id=tc['id'],
                        name=tc['function']['name'],
                        arguments=args,
                    ))
                except Exception as e:
                    logger.error(f"Failed to process tool call: {e}")
                    continue

            yield AgentResponse(
                type='tool_calls',
                tool_calls=tool_calls,
            )
        else:
            # 只有在没有工具调用时才发送 finish
            yield AgentResponse(
                type='finish',
            )

openai_llm = OpenAILLM(config.OPENAI_API_KEY, config.OPENAI_BASE_URL, config.OPENAI_MODEL)        
