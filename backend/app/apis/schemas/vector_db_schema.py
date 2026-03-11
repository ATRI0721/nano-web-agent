"""
Vector Database API Schemas

向量数据库 API 的 Pydantic 模型定义
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


# ==================== 请求模型 ====================

class CreateCollectionRequest(BaseModel):
    """创建集合请求"""
    collection_name: str = Field(..., description="集合名称", min_length=1)


class DeleteCollectionRequest(BaseModel):
    """删除集合请求"""
    collection_name: str = Field(..., description="集合名称", min_length=1)


class AddDocumentsRequest(BaseModel):
    """添加文档请求

    通过已上传文件的 ID 列表添加文档到向量数据库。
    每个文件将作为一个完整的文档存储（不分块）。
    如需分块存储，请使用 `/documents/file-with-chunking` 端点。
    """
    collection_name: str = Field(..., description="集合名称", min_length=1)
    file_ids: List[str] = Field(
        ...,
        description="已上传文件的 ID 列表",
        min_length=1
    )
    metadatas: Optional[List[Dict[str, Any]]] = Field(
        default=None,
        description="文档元数据列表（可选，会与文件信息合并）"
    )
    ids: Optional[List[str]] = Field(
        default=None,
        description="文档 ID 列表（可选，不提供则自动生成）"
    )

    class Config:
        json_schema_extra = {
            "examples": [
                {
                    "collection_name": "my_knowledge_base",
                    "file_ids": ["file_id_1", "file_id_2"],
                    "summary": "从已上传的文件添加文档（每个文件作为一个完整文档）",
                },
            ]
        }


class AddFileWithChunkingRequest(BaseModel):
    """添加文件（带分块）请求

    将文件内容自动分割成小块后存储到向量数据库，提高检索精度。
    适用于较大的文件或需要更精确语义搜索的场景。
    """
    collection_name: str = Field(..., description="集合名称", min_length=1)
    file_id: str = Field(..., description="已上传文件的 ID")
    chunker_type: str = Field(
        default="sentence",
        description="分块器类型: character（字符）, paragraph（段落）, sentence（句子，推荐）"
    )
    chunk_size: int = Field(
        default=1000,
        description="每块的最大字符数",
        ge=100,
        le=10000
    )
    chunk_overlap: int = Field(
        default=200,
        description="块之间的重叠字符数",
        ge=0,
        le=1000
    )
    metadata: Optional[Dict[str, Any]] = Field(
        default=None,
        description="额外的文档元数据（会与文件信息合并）"
    )

    class Config:
        json_schema_extra = {
            "examples": [
                {
                    "collection_name": "my_knowledge_base",
                    "file_id": "file_id_1",
                    "chunker_type": "sentence",
                    "chunk_size": 1000,
                    "chunk_overlap": 200,
                    "summary": "使用句子分块器添加文件",
                },
                {
                    "collection_name": "my_knowledge_base",
                    "file_id": "file_id_1",
                    "chunker_type": "paragraph",
                    "chunk_size": 2000,
                    "chunk_overlap": 300,
                    "summary": "使用段落分块器添加文件",
                },
            ]
        }


class GetDocumentRequest(BaseModel):
    """获取文档请求"""
    collection_name: str = Field(..., description="集合名称", min_length=1)
    document_id: str = Field(..., description="文档 ID", min_length=1)


class SearchRequest(BaseModel):
    """向量搜索请求"""
    collection_name: str = Field(..., description="集合名称", min_length=1)
    query: str = Field(..., description="查询文本", min_length=1)
    n_results: int = Field(
        default=10,
        description="返回结果数量",
        ge=1,
        le=100
    )
    where: Optional[Dict[str, Any]] = Field(
        default=None,
        description="元数据过滤条件（可选）"
    )


# ==================== 响应模型 ====================

class BaseResponse(BaseModel):
    """基础响应模型"""
    success: bool = Field(..., description="操作是否成功")
    message: str = Field(..., description="响应消息")


class CollectionListResponse(BaseModel):
    """集合列表响应"""
    collections: List[str] = Field(..., description="集合名称列表")


class AddDocumentsResponse(BaseModel):
    """添加文档响应"""
    document_ids: List[str] = Field(..., description="添加的文档 ID 列表")


class AddFileWithChunkingResponse(BaseModel):
    """添加文件（带分块）响应"""
    document_ids: List[str] = Field(..., description="添加的所有文档块 ID 列表")
    total_chunks: int = Field(..., description="生成的文档块数量")
    chunker_type: str = Field(..., description="使用的分块器类型")


class DocumentResponse(BaseModel):
    """文档响应"""
    id: str = Field(..., description="文档 ID")
    text: str = Field(..., description="文档文本")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="文档元数据")


class SearchResultItem(BaseModel):
    """搜索结果项"""
    id: str = Field(..., description="文档 ID")
    text: str = Field(..., description="文档文本")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="文档元数据")
    score: float = Field(..., description="相似度得分 (0-1)")


class SearchResponse(BaseModel):
    """搜索响应"""
    results: List[SearchResultItem] = Field(..., description="搜索结果列表")
    total: int = Field(..., description="结果总数")


class CollectionCountResponse(BaseModel):
    """集合文档数量响应"""
    collection_name: str = Field(..., description="集合名称")
    count: int = Field(..., description="文档数量")
