"""
Vector Database Service Tests

向量数据库服务测试
"""

import pytest
import asyncio
from app.infrastructure.vector_db import ChromaVectorDB
from app.application.services.vector_db import VectorDBService
from app.core.config import config
from pathlib import Path


@pytest.fixture
async def vector_db():
    """创建向量数据库实例"""
    # 使用临时目录进行测试
    test_db_dir = config.DATA_DIR / "test_vector_db"

    db = ChromaVectorDB(
        persist_dir=str(test_db_dir),
        ollama_model=config.OLLAMA_EMBEDDING_MODEL,
        ollama_base_url=config.OLLAMA_BASE_URL,
    )

    yield db

    # 清理测试数据
    import shutil
    if test_db_dir.exists():
        shutil.rmtree(test_db_dir)


@pytest.fixture
def vector_db_service(vector_db):
    """创建向量数据库服务实例"""
    return VectorDBService(db=vector_db)


class TestVectorDBService:
    """向量数据库服务测试类"""

    @pytest.mark.asyncio
    async def test_create_and_list_collections(
        self, vector_db_service: VectorDBService
    ):
        """测试创建和列出集合"""
        user_id = "test_user_1"

        # 创建集合
        result = await vector_db_service.create_collection(
            user_id=user_id,
            collection_name="test_collection",
        )
        assert result is True

        # 检查集合存在
        exists = await vector_db_service.collection_exists(
            user_id=user_id,
            collection_name="test_collection",
        )
        assert exists is True

        # 列出集合
        collections = await vector_db_service.list_collections(user_id)
        assert "test_collection" in collections

    @pytest.mark.asyncio
    async def test_add_and_search_documents(
        self, vector_db_service: VectorDBService
    ):
        """测试添加和搜索文档"""
        user_id = "test_user_2"
        collection_name = "test_search_collection"

        # 创建集合
        await vector_db_service.create_collection(user_id, collection_name)

        # 添加文档
        doc_ids = await vector_db_service.add_documents(
            user_id=user_id,
            collection_name=collection_name,
            texts=[
                "Python 是一种高级编程语言",
                "JavaScript 是一种脚本语言",
                "FastAPI 是一个现代的 Python Web 框架",
            ],
            metadatas=[
                {"category": "programming", "language": "python"},
                {"category": "programming", "language": "javascript"},
                {"category": "framework", "language": "python"},
            ],
        )
        assert len(doc_ids) == 3

        # 统计文档数量
        count = await vector_db_service.count_documents(user_id, collection_name)
        assert count == 3

        # 搜索文档
        results = await vector_db_service.search(
            user_id=user_id,
            collection_name=collection_name,
            query="Python 编程",
            n_results=2,
        )

        assert len(results) <= 2
        assert all("id" in r for r in results)
        assert all("text" in r for r in results)
        assert all("score" in r for r in results)

    @pytest.mark.asyncio
    async def test_delete_documents(
        self, vector_db_service: VectorDBService
    ):
        """测试删除文档"""
        user_id = "test_user_3"
        collection_name = "test_delete_collection"

        # 创建集合并添加文档
        await vector_db_service.create_collection(user_id, collection_name)
        doc_ids = await vector_db_service.add_documents(
            user_id=user_id,
            collection_name=collection_name,
            texts=["文档 1", "文档 2", "文档 3"],
        )

        # 删除文档
        deleted_count = await vector_db_service.delete_documents(
            user_id=user_id,
            collection_name=collection_name,
            document_ids=[doc_ids[0], doc_ids[1]],
        )
        assert deleted_count == 2

        # 验证文档数量
        count = await vector_db_service.count_documents(user_id, collection_name)
        assert count == 1

    @pytest.mark.asyncio
    async def test_get_document(
        self, vector_db_service: VectorDBService
    ):
        """测试获取单个文档"""
        user_id = "test_user_4"
        collection_name = "test_get_collection"

        # 创建集合并添加文档
        await vector_db_service.create_collection(user_id, collection_name)
        doc_ids = await vector_db_service.add_documents(
            user_id=user_id,
            collection_name=collection_name,
            texts=["测试文档"],
            metadatas=[{"key": "value"}],
        )

        # 获取文档
        doc = await vector_db_service.get_document(
            user_id=user_id,
            collection_name=collection_name,
            document_id=doc_ids[0],
        )

        assert doc is not None
        assert doc["id"] == doc_ids[0]
        assert doc["text"] == "测试文档"
        assert doc["metadata"]["key"] == "value"

    @pytest.mark.asyncio
    async def test_delete_collection(
        self, vector_db_service: VectorDBService
    ):
        """测试删除集合"""
        user_id = "test_user_5"
        collection_name = "test_delete_coll"

        # 创建集合
        await vector_db_service.create_collection(user_id, collection_name)
        exists = await vector_db_service.collection_exists(user_id, collection_name)
        assert exists is True

        # 删除集合
        result = await vector_db_service.delete_collection(user_id, collection_name)
        assert result is True

        # 验证集合不存在
        exists = await vector_db_service.collection_exists(user_id, collection_name)
        assert exists is False


@pytest.mark.asyncio
async def test_user_isolation():
    """测试用户隔离功能"""
    test_db_dir = config.DATA_DIR / "test_vector_db_isolation"

    try:
        db = ChromaVectorDB(
            persist_dir=str(test_db_dir),
            ollama_model=config.OLLAMA_EMBEDDING_MODEL,
            ollama_base_url=config.OLLAMA_BASE_URL,
        )
        service = VectorDBService(db=db)

        # 用户 1 创建集合
        user1_id = "user_1"
        await service.create_collection(user1_id, "shared_collection")
        await service.add_documents(
            user1_id,
            "shared_collection",
            texts=["用户 1 的文档"],
        )

        # 用户 2 创建同名集合
        user2_id = "user_2"
        await service.create_collection(user2_id, "shared_collection")
        await service.add_documents(
            user2_id,
            "shared_collection",
            texts=["用户 2 的文档"],
        )

        # 验证用户 1 只能看到自己的文档
        user1_results = await service.search(
            user1_id,
            "shared_collection",
            "文档",
            n_results=5,
        )
        assert len(user1_results) == 1
        assert user1_results[0]["text"] == "用户 1 的文档"

        # 验证用户 2 只能看到自己的文档
        user2_results = await service.search(
            user2_id,
            "shared_collection",
            "文档",
            n_results=5,
        )
        assert len(user2_results) == 1
        assert user2_results[0]["text"] == "用户 2 的文档"

        # 清理
        await db.close()

    finally:
        # 清理测试数据
        import shutil
        if test_db_dir.exists():
            shutil.rmtree(test_db_dir)


if __name__ == "__main__":
    # 运行单个测试
    asyncio.run(test_user_isolation())
    print("User isolation test passed!")
