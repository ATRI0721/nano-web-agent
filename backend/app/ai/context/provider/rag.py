"""
RAG 上下文提供者 - 检索增强生成上下文提供器

从 VectorDBService 检索相关文档，并将结果作为 system 消息添加到上下文中。

当对话需要使用知识库信息时，此 provider 会：
1. 从请求中提取查询内容
2. 调用 VectorDBService.search() 检索相关文档
3. 将检索结果转换为 role="system" 的 AgentMessage
4. 添加到上下文消息列表结尾
"""

from typing import Any, Optional

from app.ai.context.base import Context
from app.ai.context.provider.base import ContextProvider
from app.ai.schema import AgentRequest
from app.application.schema.message import AgentTaskMessage
from app.core.logger import logger
from app.core.utils import generate_uuid


class RAGProvider(ContextProvider):
    """RAG 上下文提供者（使用向量数据库检索增强）

    使用延迟初始化避免循环依赖问题
    """

    def __init__(self, vector_db_service=None):
        """初始化 RAGProvider

        Args:
            vector_db_service: 向量数据库服务（可选，延迟初始化）
        """
        self._vector_db_service = vector_db_service
        self._vector_db_client = None
        self._conversation_storage = None

    async def _get_vector_db_client(self):
        """获取向量数据库客户端（延迟初始化避免循环依赖）"""
        if self._vector_db_client is None:
            from app.core.container import container
            self._vector_db_client = container.vector_db_service()
        return self._vector_db_client

    async def _get_conversation_storage(self):
        """获取对话存储（延迟初始化）"""
        if self._conversation_storage is None:
            from app.core.container import container
            self._conversation_storage = container.conversation_storage()
        return self._conversation_storage

    @property
    def name(self) -> str:
        """提供者名称"""
        return "rag"

    @property
    def description(self) -> str:
        """提供者描述"""
        return "从向量数据库检索相关文档，将检索结果作为 system 消息添加到上下文"

    @property
    def parameters(self) -> dict[str, Any]:
        """参数架构"""
        return {
            "type": "object",
            "properties": {
                "user_email": {
                    "type": "string",
                    "description": "用户邮箱",
                },
                "rag_collection_name": {
                    "type": "string",
                    "description": "集合名称",
                },
                "rag_n_results": {
                    "type": "integer",
                    "description": "返回结果数量",
                    "default": 5,
                    "minimum": 1,
                    "maximum": 20,
                },
                "rag_where": {
                    "type": "object",
                    "description": "元数据过滤条件",
                }
            },
            "required": ["user_email", "rag_collection_name"]
        }

    async def provide(self, context: Context, request: AgentTaskMessage) -> Context:
        """从向量数据库检索相关文档并添加到上下文

        Args:
            context: 当前上下文
            request: Agent 任务消息

        Returns:
            包含 RAG 检索结果消息的新上下文
        """
        if request.trigger_type != "user_input":
            # 仅在用户输入触发时执行 RAG 检索
            return context

        # 从容器获取 VectorDBService（延迟初始化）
        try:
            vector_db_service = await self._get_vector_db_client()
        except Exception as e:
            logger.warning(f"VectorDBService not available: {e}")
            return context

        # 从 meta 中获取 RAG 参数
        meta = request.meta or {}
        user_email = meta.get("user_email")
        collection_name = meta.get("rag_collection_name")
        n_results = meta.get("rag_n_results", 5)
        where = meta.get("rag_where")

        # 验证必需参数
        if not user_email or not collection_name:
            logger.debug(
                "RAG parameters not provided in request meta. "
                "Expected: user_email, rag_collection_name"
            )
            return context

        # 获取查询内容 - 使用上下文中的最后一条用户消息
        query = self._extract_query(context)
        if not query:
            logger.warning("No query found in context for RAG search")
            return context

        try:
            # 执行向量搜索
            results = await vector_db_service.search(
                user_email=user_email,
                collection_name=collection_name,
                query=query,
                n_results=n_results,
                where=where,
            )

            if not results:
                logger.info(
                    f"No results found for RAG search in collection '{collection_name}' "
                    f"for user '{user_email}'"
                )
                return context

            # 构建 RAG 检索结果消息
            content = self._format_rag_results(results, collection_name)

            rag_message = AgentRequest(
                role="system",
                content=content,
            )

            # 获取对话存储（延迟初始化）
            conversation_storage = await self._get_conversation_storage()
            await conversation_storage.save_message(
                conversation_id=request.conversation_id,
                message_id=generate_uuid(),
                role=rag_message.role,
                content=rag_message.content,
            )

            new_messages = context.messages + [rag_message]

            logger.info(
                f"Added {len(results)} RAG results from collection '{collection_name}' "
                f"to context for conversation '{request.conversation_id}' "
                f"(cached to meta)"
            )

            return Context(messages=new_messages)

        except Exception as e:
            logger.error(f"Failed to perform RAG search: {e}")
            # 返回原上下文，不影响其他流程
            return context

    def _extract_query(self, context: Context) -> Optional[str]:
        """从上下文中提取查询内容

        Args:
            context: 当前上下文

        Returns:
            查询文本，如果没有找到则返回 None
        """
        # 查找最后一条用户消息作为查询
        for msg in reversed(context.messages):
            if msg.role == "user":
                return msg.content

        return None

    def _format_rag_results(self, results: list[dict], collection_name: str) -> str:
        """格式化 RAG 检索结果为系统消息

        Args:
            results: 检索结果列表
            collection_name: 集合名称

        Returns:
            格式化的系统消息内容
        """
        lines = [
            f"[RAG Context from '{collection_name}']",
            f"Found {len(results)} relevant documents:",
            "",
        ]

        for i, result in enumerate(results, 1):
            lines.append(f"Document {i} (score: {result['score']:.4f}):")
            lines.append(f"Content: {result['text']}")

            # 添加元数据信息
            if result.get("metadata"):
                metadata_str = ", ".join(
                    f"{k}={v}" for k, v in result["metadata"].items()
                )
                lines.append(f"Metadata: {metadata_str}")

            lines.append("")  # 空行分隔

        return "\n".join(lines)
