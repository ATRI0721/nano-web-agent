"""
向量数据库服务接口
提供向量存储检索和文档管理功能，支持用户级隔离
"""

from abc import ABC, abstractmethod
from typing import Optional, List, Any, Dict
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Document:
    """文档数据类"""
    id: str
    text: str
    metadata: Dict[str, Any]
    embedding: Optional[List[float]] = None


@dataclass
class SearchResult:
    """搜索结果数据类"""
    id: str
    text: str
    metadata: Dict[str, Any]
    score: float


class IVectorDatabase(ABC):
    """向量数据库服务接口"""

    @abstractmethod
    async def create_collection(self, user_email: str, collection_name: str) -> bool:
        """创建集合"""
        pass

    @abstractmethod
    async def delete_collection(self, user_email: str, collection_name: str) -> bool:
        """删除集合"""
        pass

    @abstractmethod
    async def list_collections(self, user_email: str) -> List[str]:
        """列出所有集合"""
        pass

    @abstractmethod
    async def collection_exists(self, user_email: str, collection_name: str) -> bool:
        """检查集合是否存在"""
        pass

    @abstractmethod
    async def add_documents(
        self,
        user_email: str,
        collection_name: str,
        documents: List[Document],
    ) -> List[str]:
        """添加文档到集合"""
        pass

    @abstractmethod
    async def delete_documents(
        self,
        user_email: str,
        collection_name: str,
        document_ids: List[str],
    ) -> int:
        """从集合中删除文档"""
        pass

    @abstractmethod
    async def search(
        self,
        user_email: str,
        collection_name: str,
        query: str,
        n_results: int = 10,
        where: Optional[Dict[str, Any]] = None,
    ) -> List[SearchResult]:
        """向量相似度搜索"""
        pass

    @abstractmethod
    async def get_document(
        self,
        user_email: str,
        collection_name: str,
        document_id: str,
    ) -> Optional[Document]:
        """获取单个文档"""
        pass

    @abstractmethod
    async def count_documents(
        self,
        user_email: str,
        collection_name: str,
    ) -> int:
        """统计文档数量"""
        pass
