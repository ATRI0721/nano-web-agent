"""附件上下文提供者 - 从用户上传的文件中提取文本内容"""

from typing import Any

from app.ai.context.base import Context
from app.ai.context.provider.base import ContextProvider
from app.ai.schema import AgentMessage
from app.application.schema.message import AgentTaskMessage
from app.core.logger import logger


class AttachmentProvider(ContextProvider):
    """附件上下文提供者

    从用户上传的文件中提取文本内容，并将其注入到 Agent 上下文中

    支持的文件类型：
    - 纯文本文件（text/*）
    - JSON、JavaScript、XML、YAML、SQL 等结构化文本
    """

    def __init__(self):
        """初始化附件提供者"""
        self._file_service = None

    def _get_file_service(self):
        """延迟获取文件服务实例

        使用延迟加载避免循环导入
        """
        if self._file_service is None:
            from app.core.container import container
            self._file_service = container.file_service()
        return self._file_service

    @property
    def name(self) -> str:
        """提供者名称"""
        return "attachment"

    @property
    def description(self) -> str:
        """提供者描述"""
        return "从用户上传的文件中提取文本内容，自动注入到 Agent 上下文中"

    @property
    def parameters(self) -> dict[str, Any]:
        """参数架构"""
        return {}

    async def provide(self, context: Context, request: AgentTaskMessage) -> Context:
        """提供附件内容到 Agent 上下文

        Args:
            context: 当前上下文
            request: Agent 任务消息

        Returns:
            包含附件内容的更新上下文
        """
        # 从 meta 中获取附件列表和用户邮箱
        attachments = request.meta.get("attachments")
        user_email = request.meta.get("user_email")

        # 检查必需参数
        if not attachments or not isinstance(attachments, list):
            return context
        
        if len(attachments) == 0 or len(attachments) > 3:
            logger.warning(f"Invalid number of attachments: {len(attachments)}. Skipping attachment processing.")
            return context

        if not user_email:
            logger.warning("No user_email found in request meta, skipping attachments")
            return context

        # 从提供者配置中获取参数
        max_length = request.meta.get("attachment_max_length", 10000)
        include_metadata = request.meta.get("attachment_include_metadata", True)

        file_service = self._get_file_service()
        attachment_contents = []

        for file_id in attachments:
            try:
                # 提取文件文本内容
                text = await file_service.extract_file_text(
                    file_id=file_id,
                    user_email=user_email,
                    max_length=max_length
                )

                if not text:
                    logger.warning(f"Failed to extract text from file: {file_id}")
                    continue

                # 获取文件元数据
                if include_metadata:
                    metadata = await file_service.get_file_info(file_id, user_email)
                    if metadata:
                        file_info = (
                            f"**文件**: {metadata.filename}\n"
                            f"**类型**: {metadata.content_type}\n"
                            f"**大小**: {metadata.file_size} 字节\n"
                            f"**ID**: {file_id}\n\n"
                        )
                    else:
                        file_info = f"**文件ID**: {file_id}\n\n"
                else:
                    file_info = ""

                # 添加到附件内容列表
                attachment_contents.append(f"{file_info}```\n{text}\n```")

            except Exception as e:
                logger.error(f"Error processing attachment {file_id}: {e}", exc_info=True)
                continue

        # 如果没有成功提取任何附件内容，返回原上下文
        if not attachment_contents:
            logger.warning(f"No attachment content extracted from {len(attachments)} file(s)")
            return context

        # 合并所有附件内容为单条系统消息
        attachments_text = "# 用户附件内容\n\n" + "\n\n---\n\n".join(attachment_contents)
        attachment_message = AgentMessage(role="system", content=attachments_text)

        # 将附件消息追加到最后一条用户消息之后
        messages = context.messages.copy()
        user_messages = [msg for msg in messages if msg.role == "user"]
        if user_messages:
            last_user_message = user_messages[-1]
            index = messages.index(last_user_message)
            messages.insert(index + 1, attachment_message)
        else:
            messages.append(attachment_message)
        return Context(messages)
