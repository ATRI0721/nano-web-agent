"""
ChromaDB Vector Database Implementation

基于 ChromaDB 的向量数据库实现
使用 User-Per-Database 模式实现用户隔离
"""

from typing import Optional, List, Dict, Any
import httpx
import chromadb

from app.application.interfaces import IVectorDatabase, Document, SearchResult
from app.core.config import config
from app.core.logger import logger


class OllamaEmbedding:
    """
    Ollama 嵌入模型适配器

    使用 Ollama API 生成文本嵌入向量
    """

    def __init__(
        self,
        model: str = "quentinz/bge-large-zh-v1.5:latest",
        base_url: str = "http://localhost:11434",
    ):
        """
        初始化 Ollama 嵌入模型

        Args:
            model: 模型名称
            base_url: Ollama API 地址
        """
        self._model = model
        self._base_url = base_url.rstrip("/")
        self._client = httpx.AsyncClient(timeout=60.0)

    async def embed(self, texts: List[str]) -> List[List[float]]:
        """
        生成文本嵌入向量

        Args:
            texts: 文本列表

        Returns:
            嵌入向量列表
        """
        try:
            embeddings = []

            for text in texts:
                response = await self._client.post(
                    f"{self._base_url}/api/embeddings",
                    json={
                        "model": self._model,
                        "prompt": text,
                    },
                )
                response.raise_for_status()
                data = response.json()
                embeddings.append(data["embedding"])

            return embeddings

        except Exception as e:
            logger.error(f"Failed to generate embeddings: {e}")
            raise

    async def close(self):
        """关闭 HTTP 客户端"""
        await self._client.aclose()


class ChromaVectorDB(IVectorDatabase):
    """
    ChromaDB 向量数据库实现

    职责:
    - 使用 ChromaDB 作为向量存储后端
    - 采用 User-Per-Database 模式实现用户隔离
    - 使用 Ollama 生成嵌入向量

    注意:
    - 每个用户拥有独立的数据库
    - 集合路径: {VECTOR_DB_DIR}/{user_id}/{collection_name}
    """

    def __init__(
        self,
        persist_dir: Optional[str] = None,
        ollama_model: str = "quentinz/bge-large-zh-v1.5:latest",
        ollama_base_url: str = "http://localhost:11434",
    ):
        """
        初始化 ChromaDB 向量数据库

        Args:
            persist_dir: 持久化目录
            ollama_model: Ollama 模型名称
            ollama_base_url: Ollama API 地址
        """
        

        if persist_dir is None:
            persist_dir = str(config.DATA_DIR / "vector_db")

        self._persist_dir = persist_dir
        self._ollama_model = ollama_model
        self._ollama_base_url = ollama_base_url

        # 初始化 Ollama 嵌入模型
        self._embedding_function = OllamaEmbedding(
            model=ollama_model,
            base_url=ollama_base_url,
        )

        # 创建 ChromaDB 客户端
        self._client = chromadb.PersistentClient(path=persist_dir)

        # 用户数据库缓存
        self._user_databases: Dict[str, Any] = {}

        logger.info(
            f"Initialized ChromaDB at '{persist_dir}' "
            f"with Ollama model '{ollama_model}'"
        )

    def _get_user_database(self, user_email: str):
        """
        获取用户的数据库实例

        Args:
            user_email: 用户邮箱

        Returns:
            用户专属的 ChromaDB Client
        """
        if user_email not in self._user_databases:
            # 为用户创建独立的数据库目录
            user_db_path = f"{self._persist_dir}/{user_email}"

            # 使用 ChromaDB 的 User-Per-Database 模式
            self._user_databases[user_email] = chromadb.PersistentClient(
                path=user_db_path,
                tenant="default_tenant",
                database="default_database",
            )

            logger.debug(f"Created database for user '{user_email}' at '{user_db_path}'")

        return self._user_databases[user_email]

    def _get_or_create_collection(
        self,
        user_email: str,
        collection_name: str,
    ):
        """
        获取或创建集合

        Args:
            user_email: 用户邮箱
            collection_name: 集合名称

        Returns:
            ChromaDB Collection 对象
        """
        user_db = self._get_user_database(user_email)

        try:
            collection = user_db.get_collection(name=collection_name)
        except Exception:
            # 集合不存在，创建新集合
            collection = user_db.create_collection(
                name=collection_name,
                metadata={"hnsw:space": "cosine"},  # 使用余弦相似度
            )
            logger.info(
                f"Created collection '{collection_name}' for user '{user_email}'"
            )

        return collection

    async def create_collection(self, user_email: str, collection_name: str) -> bool:
        """创建集合"""
        user_db = self._get_user_database(user_email)

        try:
            # 尝试获取集合
            user_db.get_collection(name=collection_name)
            # 集合已存在
            return False
        except Exception:
            # 集合不存在，创建新集合
            user_db.create_collection(
                name=collection_name,
                metadata={"hnsw:space": "cosine"},
            )
            logger.info(
                f"Created collection '{collection_name}' for user '{user_email}'"
            )
            return True

    async def delete_collection(self, user_email: str, collection_name: str) -> bool:
        """删除集合"""
        user_db = self._get_user_database(user_email)

        try:
            user_db.delete_collection(name=collection_name)
            logger.info(
                f"Deleted collection '{collection_name}' for user '{user_email}'"
            )
            return True
        except Exception:
            # 集合不存在
            return False

    async def list_collections(self, user_email: str) -> List[str]:
        """列出用户的所有集合"""
        user_db = self._get_user_database(user_email)
        collections = user_db.list_collections()
        return [c.name for c in collections]

    async def collection_exists(self, user_email: str, collection_name: str) -> bool:
        """检查集合是否存在"""
        user_db = self._get_user_database(user_email)

        try:
            user_db.get_collection(name=collection_name)
            return True
        except Exception:
            return False

    async def add_documents(
        self,
        user_email: str,
        collection_name: str,
        documents: List[Document],
    ) -> List[str]:
        """添加文档到集合"""
        collection = self._get_or_create_collection(user_email, collection_name)

        # 提取文本和元数据
        texts = [doc.text for doc in documents]
        ids = [doc.id for doc in documents]
        metadatas = [doc.metadata for doc in documents]

        try:
            # 生成嵌入向量
            embeddings = await self._embedding_function.embed(texts)

            # 添加到集合
            collection.add(
                ids=ids,
                embeddings=embeddings,
                documents=texts,
                metadatas=metadatas,
            )

            return ids

        except Exception as e:
            logger.error(f"Failed to add documents: {e}")
            raise

    async def delete_documents(
        self,
        user_email: str,
        collection_name: str,
        document_ids: List[str],
    ) -> int:
        """从集合中删除文档"""
        collection = self._get_or_create_collection(user_email, collection_name)

        try:
            collection.delete(ids=document_ids)
            return len(document_ids)
        except Exception as e:
            logger.error(f"Failed to delete documents: {e}")
            raise

    async def search(
        self,
        user_email: str,
        collection_name: str,
        query: str,
        n_results: int = 10,
        where: Optional[Dict[str, Any]] = None,
    ) -> List[SearchResult]:
        """向量相似度搜索"""
        collection = self._get_or_create_collection(user_email, collection_name)

        try:
            # 生成查询向量
            query_embedding = await self._embedding_function.embed([query])
            query_vector = query_embedding[0]

            # 执行搜索
            results = collection.query(
                query_embeddings=[query_vector],
                n_results=n_results,
                where=where,
            )

            # 转换结果
            search_results = []

            if results["ids"] and len(results["ids"]) > 0:
                for i, doc_id in enumerate(results["ids"][0]):
                    search_results.append(
                        SearchResult(
                            id=doc_id,
                            text=results["documents"][0][i],
                            metadata=results["metadatas"][0][i]
                            if results["metadatas"]
                            else {},
                            score=1.0 - results["distances"][0][i]
                            if results["distances"]
                            else 0.0,  # 转换距离为相似度
                        )
                    )

            return search_results

        except Exception as e:
            logger.error(f"Failed to search: {e}")
            raise

    async def get_document(
        self,
        user_email: str,
        collection_name: str,
        document_id: str,
    ) -> Optional[Document]:
        """获取单个文档"""
        collection = self._get_or_create_collection(user_email, collection_name)

        try:
            results = collection.get(ids=[document_id])

            if not results["ids"] or len(results["ids"]) == 0:
                return None

            return Document(
                id=results["ids"][0],
                text=results["documents"][0] if results["documents"] else "",
                metadata=results["metadatas"][0] if results["metadatas"] else {},
            )

        except Exception as e:
            logger.error(f"Failed to get document: {e}")
            raise

    async def count_documents(
        self,
        user_email: str,
        collection_name: str,
    ) -> int:
        """统计集合中的文档数量"""
        collection = self._get_or_create_collection(user_email, collection_name)

        try:
            return collection.count()
        except Exception as e:
            logger.error(f"Failed to count documents: {e}")
            raise

    async def close(self):
        """关闭数据库连接"""
        await self._embedding_function.close()
