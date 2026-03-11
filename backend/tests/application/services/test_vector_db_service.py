"""
向量数据库服务单元测试
"""

import pytest
from unittest.mock import AsyncMock, Mock
from uuid import uuid4

from app.application.services.vector_db import VectorDBService
from app.application.interfaces import IVectorDatabase, Document, SearchResult


@pytest.fixture
def mock_vector_db():
    """Mock向量数据库"""
    db = AsyncMock()
    db.create_collection = AsyncMock()
    db.delete_collection = AsyncMock()
    db.list_collections = AsyncMock()
    db.collection_exists = AsyncMock()
    db.add_documents = AsyncMock()
    db.delete_documents = AsyncMock()
    db.get_document = AsyncMock()
    db.count_documents = AsyncMock()
    db.search = AsyncMock()
    return db


@pytest.fixture
def vector_db_service(mock_vector_db):
    """创建向量数据库服务实例"""
    return VectorDBService(db=mock_vector_db)


@pytest.fixture
def sample_documents():
    """示例文档"""
    return [
        Document(
            id="doc_1",
            text="First document",
            metadata={"category": "test"}
        ),
        Document(
            id="doc_2",
            text="Second document",
            metadata={"category": "example"}
        )
    ]


@pytest.fixture
def sample_search_results():
    """示例搜索结果"""
    return [
        SearchResult(
            id="doc_1",
            text="First document",
            metadata={"category": "test"},
            score=0.95
        ),
        SearchResult(
            id="doc_2",
            text="Second document",
            metadata={"category": "example"},
            score=0.85
        )
    ]


@pytest.mark.asyncio
class TestVectorDBServiceInitialization:
    """测试向量数据库服务初始化"""

    def test_initialization(self, vector_db_service, mock_vector_db):
        """测试服务初始化"""
        assert vector_db_service._db is not None
        assert vector_db_service._db == mock_vector_db


@pytest.mark.asyncio
class TestVectorDBServiceCollections:
    """测试集合管理"""

    async def test_create_collection_success(self, vector_db_service, mock_vector_db):
        """测试成功创建集合"""
        mock_vector_db.create_collection = AsyncMock(return_value=True)

        result = await vector_db_service.create_collection(
            user_email="user@example.com",
            collection_name="test_collection"
        )

        assert result is True
        mock_vector_db.create_collection.assert_called_once_with(
            "user@example.com", "test_collection"
        )

    async def test_create_collection_already_exists(self, vector_db_service, mock_vector_db):
        """测试创建已存在的集合"""
        mock_vector_db.create_collection = AsyncMock(return_value=False)

        result = await vector_db_service.create_collection(
            user_email="user@example.com",
            collection_name="existing_collection"
        )

        assert result is False

    async def test_create_collection_exception(self, vector_db_service, mock_vector_db):
        """测试创建集合时抛出异常"""
        mock_vector_db.create_collection = AsyncMock(
            side_effect=Exception("Database error")
        )

        with pytest.raises(Exception, match="Database error"):
            await vector_db_service.create_collection(
                user_email="user@example.com",
                collection_name="test_collection"
            )

    async def test_delete_collection_success(self, vector_db_service, mock_vector_db):
        """测试成功删除集合"""
        mock_vector_db.delete_collection = AsyncMock(return_value=True)

        result = await vector_db_service.delete_collection(
            user_email="user@example.com",
            collection_name="test_collection"
        )

        assert result is True
        mock_vector_db.delete_collection.assert_called_once()

    async def test_delete_collection_not_found(self, vector_db_service, mock_vector_db):
        """测试删除不存在的集合"""
        mock_vector_db.delete_collection = AsyncMock(return_value=False)

        result = await vector_db_service.delete_collection(
            user_email="user@example.com",
            collection_name="nonexistent"
        )

        assert result is False

    async def test_list_collections_success(self, vector_db_service, mock_vector_db):
        """测试成功列出集合"""
        collections = ["collection1", "collection2", "collection3"]
        mock_vector_db.list_collections = AsyncMock(return_value=collections)

        result = await vector_db_service.list_collections("user@example.com")

        assert len(result) == 3
        assert result == collections

    async def test_list_collections_empty(self, vector_db_service, mock_vector_db):
        """测试列出空集合列表"""
        mock_vector_db.list_collections = AsyncMock(return_value=[])

        result = await vector_db_service.list_collections("user@example.com")

        assert result == []

    async def test_collection_exists_true(self, vector_db_service, mock_vector_db):
        """测试集合存在"""
        mock_vector_db.collection_exists = AsyncMock(return_value=True)

        result = await vector_db_service.collection_exists(
            user_email="user@example.com",
            collection_name="existing_collection"
        )

        assert result is True

    async def test_collection_exists_false(self, vector_db_service, mock_vector_db):
        """测试集合不存在"""
        mock_vector_db.collection_exists = AsyncMock(return_value=False)

        result = await vector_db_service.collection_exists(
            user_email="user@example.com",
            collection_name="nonexistent"
        )

        assert result is False


@pytest.mark.asyncio
class TestVectorDBServiceDocuments:
    """测试文档管理"""

    async def test_add_documents_success(self, vector_db_service, mock_vector_db):
        """测试成功添加文档"""
        texts = ["Document 1", "Document 2"]
        mock_vector_db.add_documents = AsyncMock(return_value=["id_1", "id_2"])

        result = await vector_db_service.add_documents(
            user_email="user@example.com",
            collection_name="test_collection",
            texts=texts
        )

        assert len(result) == 2
        assert result == ["id_1", "id_2"]
        mock_vector_db.add_documents.assert_called_once()

    async def test_add_documents_with_metadata(self, vector_db_service, mock_vector_db):
        """测试添加带元数据的文档"""
        texts = ["Document 1", "Document 2"]
        metadatas = [
            {"category": "test"},
            {"category": "example"}
        ]
        mock_vector_db.add_documents = AsyncMock(return_value=["id_1", "id_2"])

        result = await vector_db_service.add_documents(
            user_email="user@example.com",
            collection_name="test_collection",
            texts=texts,
            metadatas=metadatas
        )

        assert len(result) == 2

        # 验证文档包含元数据
        call_args = mock_vector_db.add_documents.call_args
        documents = call_args[1]['documents']
        assert documents[0].metadata == {"category": "test"}
        assert documents[1].metadata == {"category": "example"}

    async def test_add_documents_with_ids(self, vector_db_service, mock_vector_db):
        """测试添加指定ID的文档"""
        texts = ["Document 1"]
        ids = ["custom_id"]
        mock_vector_db.add_documents = AsyncMock(return_value=["custom_id"])

        result = await vector_db_service.add_documents(
            user_email="user@example.com",
            collection_name="test_collection",
            texts=texts,
            ids=ids
        )

        assert result == ["custom_id"]

        # 验证使用指定ID
        call_args = mock_vector_db.add_documents.call_args
        documents = call_args[1]['documents']
        assert documents[0].id == "custom_id"

    async def test_add_documents_empty_texts(self, vector_db_service):
        """测试添加空文本列表"""
        with pytest.raises(ValueError, match="texts cannot be empty"):
            await vector_db_service.add_documents(
                user_email="user@example.com",
                collection_name="test_collection",
                texts=[]
            )

    async def test_add_documents_mismatched_metadata_length(self, vector_db_service):
        """测试元数据长度不匹配"""
        with pytest.raises(ValueError, match="Length of metadatas.*must match"):
            await vector_db_service.add_documents(
                user_email="user@example.com",
                collection_name="test_collection",
                texts=["Doc 1", "Doc 2"],
                metadatas=[{"key": "value"}]  # Only one metadata for two texts
            )

    async def test_add_documents_mismatched_ids_length(self, vector_db_service):
        """测试ID长度不匹配"""
        with pytest.raises(ValueError, match="Length of ids.*must match"):
            await vector_db_service.add_documents(
                user_email="user@example.com",
                collection_name="test_collection",
                texts=["Doc 1", "Doc 2"],
                ids=["id_1"]  # Only one ID for two texts
            )

    async def test_add_documents_generates_ids(self, vector_db_service, mock_vector_db):
        """测试自动生成ID"""
        texts = ["Document 1", "Document 2"]
        mock_vector_db.add_documents = AsyncMock(return_value=["id_1", "id_2"])

        await vector_db_service.add_documents(
            user_email="user@example.com",
            collection_name="test_collection",
            texts=texts
        )

        # 验证ID被生成
        call_args = mock_vector_db.add_documents.call_args
        documents = call_args[1]['documents']
        assert len(documents) == 2
        assert documents[0].id is not None
        assert documents[1].id is not None

    async def test_delete_documents_success(self, vector_db_service, mock_vector_db):
        """测试成功删除文档"""
        document_ids = ["doc_1", "doc_2", "doc_3"]
        mock_vector_db.delete_documents = AsyncMock(return_value=3)

        result = await vector_db_service.delete_documents(
            user_email="user@example.com",
            collection_name="test_collection",
            document_ids=document_ids
        )

        assert result == 3
        mock_vector_db.delete_documents.assert_called_once()

    async def test_delete_documents_empty_list(self, vector_db_service, mock_vector_db):
        """测试删除空文档列表"""
        result = await vector_db_service.delete_documents(
            user_email="user@example.com",
            collection_name="test_collection",
            document_ids=[]
        )

        assert result == 0
        mock_vector_db.delete_documents.assert_not_called()

    async def test_delete_documents_partial_success(self, vector_db_service, mock_vector_db):
        """测试部分文档删除成功"""
        document_ids = ["doc_1", "doc_2", "doc_3"]
        mock_vector_db.delete_documents = AsyncMock(return_value=2)

        result = await vector_db_service.delete_documents(
            user_email="user@example.com",
            collection_name="test_collection",
            document_ids=document_ids
        )

        assert result == 2

    async def test_get_document_success(self, vector_db_service, mock_vector_db):
        """测试成功获取文档"""
        doc = Document(
            id="doc_1",
            text="Document content",
            metadata={"key": "value"}
        )
        mock_vector_db.get_document = AsyncMock(return_value=doc)

        result = await vector_db_service.get_document(
            user_email="user@example.com",
            collection_name="test_collection",
            document_id="doc_1"
        )

        assert result is not None
        assert result["id"] == "doc_1"
        assert result["text"] == "Document content"
        assert result["metadata"] == {"key": "value"}

    async def test_get_document_not_found(self, vector_db_service, mock_vector_db):
        """测试获取不存在的文档"""
        mock_vector_db.get_document = AsyncMock(return_value=None)

        result = await vector_db_service.get_document(
            user_email="user@example.com",
            collection_name="test_collection",
            document_id="nonexistent"
        )

        assert result is None

    async def test_count_documents_success(self, vector_db_service, mock_vector_db):
        """测试成功统计文档数量"""
        mock_vector_db.count_documents = AsyncMock(return_value=42)

        result = await vector_db_service.count_documents(
            user_email="user@example.com",
            collection_name="test_collection"
        )

        assert result == 42

    async def test_count_documents_empty_collection(self, vector_db_service, mock_vector_db):
        """测试统计空集合文档数量"""
        mock_vector_db.count_documents = AsyncMock(return_value=0)

        result = await vector_db_service.count_documents(
            user_email="user@example.com",
            collection_name="empty_collection"
        )

        assert result == 0


@pytest.mark.asyncio
class TestVectorDBServiceSearch:
    """测试向量搜索"""

    async def test_search_success(self, vector_db_service, mock_vector_db, sample_search_results):
        """测试成功搜索"""
        mock_vector_db.search = AsyncMock(return_value=sample_search_results)

        result = await vector_db_service.search(
            user_email="user@example.com",
            collection_name="test_collection",
            query="search query",
            n_results=5
        )

        assert len(result) == 2
        assert result[0]["id"] == "doc_1"
        assert result[0]["score"] == 0.95
        assert result[1]["id"] == "doc_2"

    async def test_search_with_where_filter(self, vector_db_service, mock_vector_db, sample_search_results):
        """测试带过滤条件的搜索"""
        mock_vector_db.search = AsyncMock(return_value=sample_search_results)

        where_filter = {"category": "test"}

        result = await vector_db_service.search(
            user_email="user@example.com",
            collection_name="test_collection",
            query="search query",
            n_results=10,
            where=where_filter
        )

        assert len(result) == 2

        # 验证where参数被传递
        call_args = mock_vector_db.search.call_args
        assert call_args[1]['where'] == where_filter

    async def test_search_empty_query(self, vector_db_service):
        """测试空查询字符串"""
        with pytest.raises(ValueError, match="query cannot be empty"):
            await vector_db_service.search(
                user_email="user@example.com",
                collection_name="test_collection",
                query="",
                n_results=10
            )

    async def test_search_invalid_n_results(self, vector_db_service):
        """测试无效的n_results参数"""
        with pytest.raises(ValueError, match="n_results must be greater than 0"):
            await vector_db_service.search(
                user_email="user@example.com",
                collection_name="test_collection",
                query="valid query",
                n_results=0
            )

        with pytest.raises(ValueError, match="n_results must be greater than 0"):
            await vector_db_service.search(
                user_email="user@example.com",
                collection_name="test_collection",
                query="valid query",
                n_results=-5
            )

    async def test_search_default_n_results(self, vector_db_service, mock_vector_db, sample_search_results):
        """测试默认n_results参数"""
        mock_vector_db.search = AsyncMock(return_value=sample_search_results)

        await vector_db_service.search(
            user_email="user@example.com",
            collection_name="test_collection",
            query="search query"
        )

        # 验证使用默认值10
        call_args = mock_vector_db.search.call_args
        assert call_args[1]['n_results'] == 10

    async def test_search_empty_results(self, vector_db_service, mock_vector_db):
        """测试搜索返回空结果"""
        mock_vector_db.search = AsyncMock(return_value=[])

        result = await vector_db_service.search(
            user_email="user@example.com",
            collection_name="test_collection",
            query="nonexistent query",
            n_results=10
        )

        assert result == []

    async def test_search_result_format(self, vector_db_service, mock_vector_db, sample_search_results):
        """测试搜索结果格式"""
        mock_vector_db.search = AsyncMock(return_value=sample_search_results)

        result = await vector_db_service.search(
            user_email="user@example.com",
            collection_name="test_collection",
            query="search query",
            n_results=10
        )

        # 验证结果格式
        for item in result:
            assert "id" in item
            assert "text" in item
            assert "metadata" in item
            assert "score" in item


@pytest.mark.asyncio
class TestVectorDBServiceValidation:
    """测试输入验证"""

    async def test_add_documents_validation(self, vector_db_service):
        """测试添加文档验证"""
        # 空文本列表
        with pytest.raises(ValueError):
            await vector_db_service.add_documents(
                user_email="user@example.com",
                collection_name="test_collection",
                texts=[]
            )

        # 元数据长度不匹配
        with pytest.raises(ValueError):
            await vector_db_service.add_documents(
                user_email="user@example.com",
                collection_name="test_collection",
                texts=["Doc 1", "Doc 2"],
                metadatas=[{"key": "value"}]
            )

        # ID长度不匹配
        with pytest.raises(ValueError):
            await vector_db_service.add_documents(
                user_email="user@example.com",
                collection_name="test_collection",
                texts=["Doc 1", "Doc 2"],
                ids=["id_1"]
            )

    async def test_search_validation(self, vector_db_service):
        """测试搜索验证"""
        # 空查询
        with pytest.raises(ValueError):
            await vector_db_service.search(
                user_email="user@example.com",
                collection_name="test_collection",
                query=""
            )

        # 无效的n_results
        with pytest.raises(ValueError):
            await vector_db_service.search(
                user_email="user@example.com",
                collection_name="test_collection",
                query="valid query",
                n_results=0
            )


@pytest.mark.asyncio
class TestVectorDBServiceErrorHandling:
    """测试错误处理"""

    async def test_create_collection_error(self, vector_db_service, mock_vector_db):
        """测试创建集合错误"""
        mock_vector_db.create_collection = AsyncMock(
            side_effect=Exception("Connection failed")
        )

        with pytest.raises(Exception, match="Connection failed"):
            await vector_db_service.create_collection(
                user_email="user@example.com",
                collection_name="test_collection"
            )

    async def test_delete_collection_error(self, vector_db_service, mock_vector_db):
        """测试删除集合错误"""
        mock_vector_db.delete_collection = AsyncMock(
            side_effect=Exception("Database error")
        )

        with pytest.raises(Exception, match="Database error"):
            await vector_db_service.delete_collection(
                user_email="user@example.com",
                collection_name="test_collection"
            )

    async def test_add_documents_error(self, vector_db_service, mock_vector_db):
        """测试添加文档错误"""
        mock_vector_db.add_documents = AsyncMock(
            side_effect=Exception("Storage error")
        )

        with pytest.raises(Exception, match="Storage error"):
            await vector_db_service.add_documents(
                user_email="user@example.com",
                collection_name="test_collection",
                texts=["Document 1"]
            )

    async def test_search_error(self, vector_db_service, mock_vector_db):
        """测试搜索错误"""
        mock_vector_db.search = AsyncMock(
            side_effect=Exception("Search failed")
        )

        with pytest.raises(Exception, match="Search failed"):
            await vector_db_service.search(
                user_email="user@example.com",
                collection_name="test_collection",
                query="search query"
            )


@pytest.mark.asyncio
class TestVectorDBServiceMultipleOperations:
    """测试多个操作"""

    async def test_collection_lifecycle(self, vector_db_service, mock_vector_db):
        """测试集合生命周期"""
        # 创建
        mock_vector_db.create_collection = AsyncMock(return_value=True)
        await vector_db_service.create_collection(
            user_email="user@example.com",
            collection_name="test_collection"
        )

        # 检查存在
        mock_vector_db.collection_exists = AsyncMock(return_value=True)
        exists = await vector_db_service.collection_exists(
            user_email="user@example.com",
            collection_name="test_collection"
        )
        assert exists is True

        # 删除
        mock_vector_db.delete_collection = AsyncMock(return_value=True)
        await vector_db_service.delete_collection(
            user_email="user@example.com",
            collection_name="test_collection"
        )

    async def test_document_lifecycle(self, vector_db_service, mock_vector_db):
        """测试文档生命周期"""
        # 添加
        mock_vector_db.add_documents = AsyncMock(return_value=["doc_1"])
        ids = await vector_db_service.add_documents(
            user_email="user@example.com",
            collection_name="test_collection",
            texts=["Document content"]
        )

        # 获取
        doc = Document(
            id="doc_1",
            text="Document content",
            metadata={}
        )
        mock_vector_db.get_document = AsyncMock(return_value=doc)
        result = await vector_db_service.get_document(
            user_email="user@example.com",
            collection_name="test_collection",
            document_id="doc_1"
        )
        assert result is not None

        # 删除
        mock_vector_db.delete_documents = AsyncMock(return_value=1)
        count = await vector_db_service.delete_documents(
            user_email="user@example.com",
            collection_name="test_collection",
            document_ids=["doc_1"]
        )
        assert count == 1

    async def test_batch_operations(self, vector_db_service, mock_vector_db):
        """测试批量操作"""
        # 批量添加
        texts = [f"Document {i}" for i in range(10)]
        ids = [f"id_{i}" for i in range(10)]
        mock_vector_db.add_documents = AsyncMock(return_value=ids)

        result = await vector_db_service.add_documents(
            user_email="user@example.com",
            collection_name="test_collection",
            texts=texts,
            ids=ids
        )
        assert len(result) == 10

        # 统计
        mock_vector_db.count_documents = AsyncMock(return_value=10)
        count = await vector_db_service.count_documents(
            user_email="user@example.com",
            collection_name="test_collection"
        )
        assert count == 10

        # 批量删除
        mock_vector_db.delete_documents = AsyncMock(return_value=10)
        deleted = await vector_db_service.delete_documents(
            user_email="user@example.com",
            collection_name="test_collection",
            document_ids=ids
        )
        assert deleted == 10
