"""
向量数据库服务 - 提供向量存储和检索功能
"""

from typing import List, Optional, Dict, Any
from uuid import uuid4

from app.application.interfaces import IVectorDatabase, Document
from app.application.utils import TextChunker, Chunk
from app.core.logger import logger


class VectorDBService:
    """向量数据库服务 - 封装向量数据库操作"""

    def __init__(self, db: IVectorDatabase):
        """初始化向量数据库服务"""
        self._db = db

    async def create_collection(
        self,
        user_email: str,
        collection_name: str,
    ) -> bool:
        """创建集合"""
        try:
            result = await self._db.create_collection(user_email, collection_name)
            if result:
                logger.info(
                    f"Created collection '{collection_name}' for user '{user_email}'"
                )
            else:
                logger.warning(
                    f"Collection '{collection_name}' already exists for user '{user_email}'"
                )
            return result
        except Exception as e:
            logger.error(
                f"Failed to create collection '{collection_name}' "
                f"for user '{user_email}': {e}"
            )
            raise

    async def delete_collection(
        self,
        user_email: str,
        collection_name: str,
    ) -> bool:
        """删除集合"""
        try:
            result = await self._db.delete_collection(user_email, collection_name)
            if result:
                logger.info(
                    f"Deleted collection '{collection_name}' for user '{user_email}'"
                )
            else:
                logger.warning(
                    f"Collection '{collection_name}' not found for user '{user_email}'"
                )
            return result
        except Exception as e:
            logger.error(
                f"Failed to delete collection '{collection_name}' "
                f"for user '{user_email}': {e}"
            )
            raise

    async def list_collections(self, user_email: str) -> List[str]:
        """列出用户的所有集合"""
        try:
            collections = await self._db.list_collections(user_email)
            logger.info(f"Listed {len(collections)} collections for user '{user_email}'")
            return collections
        except Exception as e:
            logger.error(f"Failed to list collections for user '{user_email}': {e}")
            raise

    async def collection_exists(
        self,
        user_email: str,
        collection_name: str,
    ) -> bool:
        """检查集合是否存在"""
        try:
            return await self._db.collection_exists(user_email, collection_name)
        except Exception as e:
            logger.error(
                f"Failed to check collection '{collection_name}' "
                f"existence for user '{user_email}': {e}"
            )
            raise

    async def add_documents(
        self,
        user_email: str,
        collection_name: str,
        texts: List[str],
        metadatas: Optional[List[Dict[str, Any]]] = None,
        ids: Optional[List[str]] = None,
    ) -> List[str]:
        """添加文档到集合"""
        if not texts:
            raise ValueError("texts cannot be empty")

        if metadatas is not None and len(metadatas) != len(texts):
            raise ValueError(
                f"Length of metadatas ({len(metadatas)}) must match "
                f"length of texts ({len(texts)})"
            )

        if ids is not None and len(ids) != len(texts):
            raise ValueError(
                f"Length of ids ({len(ids)}) must match "
                f"length of texts ({len(texts)})"
            )

        if ids is None:
            ids = [str(uuid4()) for _ in texts]

        documents = []
        for i, text in enumerate(texts):
            metadata = metadatas[i] if metadatas else {}
            documents.append(
                Document(
                    id=ids[i],
                    text=text,
                    metadata=metadata,
                )
            )

        try:
            added_ids = await self._db.add_documents(
                user_email=user_email,
                collection_name=collection_name,
                documents=documents,
            )
            logger.info(
                f"Added {len(added_ids)} documents to collection "
                f"'{collection_name}' for user '{user_email}'"
            )
            return added_ids
        except Exception as e:
            logger.error(
                f"Failed to add documents to collection '{collection_name}' "
                f"for user '{user_email}': {e}"
            )
            raise

    async def delete_documents(
        self,
        user_email: str,
        collection_name: str,
        document_ids: List[str],
    ) -> int:
        """从集合中删除文档"""
        if not document_ids:
            logger.warning("Empty document_ids provided for deletion")
            return 0

        try:
            count = await self._db.delete_documents(
                user_email=user_email,
                collection_name=collection_name,
                document_ids=document_ids,
            )
            logger.info(
                f"Deleted {count} documents from collection "
                f"'{collection_name}' for user '{user_email}'"
            )
            return count
        except Exception as e:
            logger.error(
                f"Failed to delete documents from collection '{collection_name}' "
                f"for user '{user_email}': {e}"
            )
            raise

    async def get_document(
        self,
        user_email: str,
        collection_name: str,
        document_id: str,
    ) -> Optional[Dict[str, Any]]:
        """获取单个文档"""
        try:
            doc = await self._db.get_document(user_email, collection_name, document_id)
            if doc:
                return {
                    "id": doc.id,
                    "text": doc.text,
                    "metadata": doc.metadata,
                }
            return None
        except Exception as e:
            logger.error(
                f"Failed to get document '{document_id}' from collection "
                f"'{collection_name}' for user '{user_email}': {e}"
            )
            raise

    async def count_documents(
        self,
        user_email: str,
        collection_name: str,
    ) -> int:
        """统计集合中的文档数量"""
        try:
            count = await self._db.count_documents(user_email, collection_name)
            logger.info(
                f"Collection '{collection_name}' for user '{user_email}' "
                f"has {count} documents"
            )
            return count
        except Exception as e:
            logger.error(
                f"Failed to count documents in collection '{collection_name}' "
                f"for user '{user_email}': {e}"
            )
            raise

    async def search(
        self,
        user_email: str,
        collection_name: str,
        query: str,
        n_results: int = 10,
        where: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        """向量相似度搜索"""
        if not query:
            raise ValueError("query cannot be empty")

        if n_results <= 0:
            raise ValueError("n_results must be greater than 0")

        try:
            results = await self._db.search(
                user_email=user_email,
                collection_name=collection_name,
                query=query,
                n_results=n_results,
                where=where,
            )
            logger.info(
                f"Found {len(results)} results for query in collection "
                f"'{collection_name}' for user '{user_email}'"
            )

            return [
                {
                    "id": r.id,
                    "text": r.text,
                    "metadata": r.metadata,
                    "score": r.score,
                }
                for r in results
            ]
        except Exception as e:
            logger.error(
                f"Failed to search in collection '{collection_name}' "
                f"for user '{user_email}': {e}"
            )
            raise

    async def add_file_with_chunking(
        self,
        user_email: str,
        collection_name: str,
        file_content: str,
        filename: str,
        chunker_type: str = "sentence",
        chunk_size: int = 1000,
        chunk_overlap: int = 200,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        添加文件到集合（带分块）

        将文件内容分割成小块后存储到向量数据库，提高检索精度。

        Args:
            user_email: 用户邮箱
            collection_name: 集合名称
            file_content: 文件文本内容
            filename: 文件名
            chunker_type: 分块器类型 ("character", "paragraph", "sentence")
            chunk_size: 每块的最大字符数
            chunk_overlap: 块之间的重叠字符数
            metadata: 额外的元数据（会与文件信息合并）

        Returns:
            包含以下键的字典：
            - document_ids: 所有文档块的 ID 列表
            - total_chunks: 分块数量
            - chunker_type: 使用的分块器类型
        """
        if not file_content:
            raise ValueError("file_content cannot be empty")

        try:
            # 使用文本分块器
            chunks: List[Chunk] = TextChunker.chunk_text(
                text=file_content,
                chunker_type=chunker_type,
                chunk_size=chunk_size,
                chunk_overlap=chunk_overlap,
            )

            if not chunks:
                raise ValueError("Failed to chunk file content")

            # 准备文档数据
            texts = [chunk.text for chunk in chunks]
            chunk_ids = [str(uuid4()) for _ in chunks]

            # 构建元数据
            metadatas: List[Dict[str, Any]] = []
            base_metadata = metadata or {}
            file_metadata = {
                "source": "file",
                "filename": filename,
                "total_chunks": len(chunks),
                "chunker_type": chunker_type,
            }

            for chunk in chunks:
                chunk_metadata = {
                    **base_metadata,
                    **file_metadata,
                    **chunk.metadata,  # 添加分块特定的元数据
                }
                metadatas.append(chunk_metadata)

            # 批量添加到向量数据库
            document_ids = await self.add_documents(
                user_email=user_email,
                collection_name=collection_name,
                texts=texts,
                metadatas=metadatas,
                ids=chunk_ids,
            )

            logger.info(
                f"Added {len(document_ids)} chunks from file '{filename}' "
                f"to collection '{collection_name}' for user '{user_email}' "
                f"using {chunker_type} chunker"
            )

            return {
                "document_ids": document_ids,
                "total_chunks": len(chunks),
                "chunker_type": chunker_type,
            }

        except ValueError:
            raise
        except Exception as e:
            logger.error(
                f"Failed to add file with chunking to collection '{collection_name}' "
                f"for user '{user_email}': {e}"
            )
            raise
