"""
Vector Database API Routes

向量数据库 API 接口
"""

from typing import List, Optional, Dict, Any
from fastapi import APIRouter, HTTPException, status

from app.apis.schemas.vector_db_schema import (
    CreateCollectionRequest,
    DeleteCollectionRequest,
    AddDocumentsRequest,
    AddFileWithChunkingRequest,
    GetDocumentRequest,
    SearchRequest,
    BaseResponse,
    CollectionListResponse,
    AddDocumentsResponse,
    AddFileWithChunkingResponse,
    DocumentResponse,
    SearchResponse,
    CollectionCountResponse,
)
from app.application.services.vector_db import VectorDBService
from app.application.services.file import FileService
from app.core.deps import CurrentUser, VectorDBServiceDep, FileServiceDep
from app.core.logger import logger


router = APIRouter(tags=["vector_db"], prefix="/vector-db")


# ==================== 集合管理 ====================

@router.post(
    "/collections",
    response_model=BaseResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_collection(
    request: CreateCollectionRequest,
    current_user: CurrentUser,
    vector_db_service: VectorDBServiceDep,
):
    """
    创建向量数据库集合

    为当前用户创建一个新的向量数据库集合。
    集合名称必须唯一，重复创建同名集合会返回成功但不会覆盖。
    """
    try:
        user_email = current_user.email
        await vector_db_service.create_collection(user_email, request.collection_name)

        return BaseResponse(
            success=True,
            message=f"Collection '{request.collection_name}' created successfully"
        )

    except Exception as e:
        logger.error(f"Failed to create collection: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create collection: {str(e)}"
        )


@router.delete("/collections", response_model=BaseResponse)
async def delete_collection(
    request: DeleteCollectionRequest,
    current_user: CurrentUser,
    vector_db_service: VectorDBServiceDep,
):
    """
    删除向量数据库集合

    删除当前用户的指定向量数据库集合及其所有文档。
    此操作不可逆，请谨慎操作。
    """
    try:
        user_email = current_user.email
        deleted = await vector_db_service.delete_collection(
            user_email, request.collection_name
        )

        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Collection '{request.collection_name}' not found"
            )

        return BaseResponse(
            success=True,
            message=f"Collection '{request.collection_name}' deleted successfully"
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete collection: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete collection: {str(e)}"
        )


@router.get("/collections", response_model=CollectionListResponse)
async def list_collections(
    current_user: CurrentUser,
    vector_db_service: VectorDBServiceDep,
):
    """
    列出所有集合

    获取当前用户的所有向量数据库集合列表。
    """
    try:
        user_email = current_user.email
        collections = await vector_db_service.list_collections(user_email)

        return CollectionListResponse(collections=collections)

    except Exception as e:
        logger.error(f"Failed to list collections: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list collections: {str(e)}"
        )


@router.get("/collections/{collection_name}/count", response_model=CollectionCountResponse)
async def count_documents(
    collection_name: str,
    current_user: CurrentUser,
    vector_db_service: VectorDBServiceDep,
):
    """
    统计集合文档数量

    统计指定集合中的文档总数。
    """
    try:
        user_email = current_user.email

        # 检查集合是否存在
        exists = await vector_db_service.collection_exists(user_email, collection_name)
        if not exists:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Collection '{collection_name}' not found"
            )

        count = await vector_db_service.count_documents(user_email, collection_name)

        return CollectionCountResponse(
            collection_name=collection_name,
            count=count
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to count documents: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to count documents: {str(e)}"
        )


# ==================== 文档管理 ====================

@router.post(
    "/documents/file-with-chunking",
    response_model=AddFileWithChunkingResponse,
    status_code=status.HTTP_201_CREATED
)
async def add_file_with_chunking(
    request: AddFileWithChunkingRequest,
    current_user: CurrentUser,
    vector_db_service: VectorDBServiceDep,
    file_service: FileServiceDep,
):
    """
    添加文件到集合（带智能分块）

    将文件内容自动分割成小块后存储到向量数据库，提高检索精度。

    **特点**：
    - 自动将大文件分割成适合语义搜索的小块
    - 支持多种分块策略：句子、段落、字符
    - 块之间有重叠，避免上下文信息丢失
    - 每个块保留原始文件信息和在文件中的位置

    **分块策略**：
    - `sentence`（推荐）：按句子分块，保持语义完整性
    - `paragraph`：按段落分块，适合结构化文档
    - `character`：按字符数分块，简单快速

    **参数说明**：
    - `chunk_size`：每块的最大字符数（默认 1000）
    - `chunk_overlap`：块之间的重叠字符数（默认 200）
    - `metadata`：可选的额外元数据

    示例：
    ```json
    {
        "collection_name": "my_knowledge_base",
        "file_id": "file_id_1",
        "chunker_type": "sentence",
        "chunk_size": 1000,
        "chunk_overlap": 200
    }
    ```
    """
    try:
        user_email = current_user.email

        # 检查集合是否存在
        exists = await vector_db_service.collection_exists(
            user_email, request.collection_name
        )
        if not exists:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Collection '{request.collection_name}' not found"
            )

        # 从文件服务读取文件内容
        result = await file_service.download_file(request.file_id, user_email)
        if result is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"File '{request.file_id}' not found"
            )

        file_content, file_metadata = result

        # 尝试解码文件内容
        try:
            text = file_content.decode('utf-8')
        except UnicodeDecodeError:
            # UTF-8 失败，尝试其他常见中文编码
            encodings = ['gbk', 'gb2312', 'big5']
            decoded = False
            for encoding in encodings:
                try:
                    text = file_content.decode(encoding)
                    decoded = True
                    logger.debug(f"Successfully decoded file {request.file_id} using {encoding}")
                    break
                except (UnicodeDecodeError, LookupError):
                    continue

            if not decoded:
                text = file_content.decode('utf-8', errors='replace')
                logger.warning(f"Failed to decode file {request.file_id} with any encoding, using replacement")

        # 构建基础元数据
        base_metadata = {
            "source": "file",
            "file_id": request.file_id,
            "filename": file_metadata.filename,
            "content_type": file_metadata.content_type,
            "file_size": file_metadata.file_size,
        }

        # 合并用户提供的元数据
        if request.metadata:
            base_metadata.update(request.metadata)

        # 使用分块服务添加文件
        result = await vector_db_service.add_file_with_chunking(
            user_email=user_email,
            collection_name=request.collection_name,
            file_content=text,
            filename=file_metadata.filename,
            chunker_type=request.chunker_type,
            chunk_size=request.chunk_size,
            chunk_overlap=request.chunk_overlap,
            metadata=base_metadata,
        )

        return AddFileWithChunkingResponse(
            document_ids=result["document_ids"],
            total_chunks=result["total_chunks"],
            chunker_type=result["chunker_type"],
        )

    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Failed to add file with chunking: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to add file with chunking: {str(e)}"
        )


@router.post(
    "/documents",
    response_model=AddDocumentsResponse,
    status_code=status.HTTP_201_CREATED
)
async def add_documents(
    request: AddDocumentsRequest,
    current_user: CurrentUser,
    vector_db_service: VectorDBServiceDep,
    file_service: FileServiceDep,
):
    """
    添加文件到集合（作为完整文档）

    将已上传的文件作为完整文档添加到向量数据库集合中。
    每个文件将被作为一个独立的文档存储，**不会进行分块**。

    **适用场景**：
    - 小文件（建议 < 2000 字符）
    - 需要保持文件完整性的场景
    - 不需要精确语义搜索的场景

    **分块存储**：
    - 对于较大的文件或需要更好的检索效果，请使用 `/documents/file-with-chunking` 端点
    - 分块存储可以提高语义搜索的准确性

    示例：
    ```json
    {
        "collection_name": "my_knowledge_base",
        "file_ids": ["file_id_1", "file_id_2"]
    }
    ```
    """
    try:
        user_email = current_user.email

        # 检查集合是否存在
        exists = await vector_db_service.collection_exists(
            user_email, request.collection_name
        )
        if not exists:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Collection '{request.collection_name}' not found"
            )

        texts: List[str] = []
        source_metadata: List[dict] = []

        # 从文件读取内容
        for file_id in request.file_ids:
            result = await file_service.download_file(file_id, user_email)
            if result is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"File '{file_id}' not found"
                )

            file_content, file_metadata = result

            # 尝试解码文件内容
            try:
                text = file_content.decode('utf-8')
            except UnicodeDecodeError:
                # UTF-8 失败，尝试其他常见中文编码
                encodings = ['gbk', 'gb2312', 'big5']
                decoded = False
                for encoding in encodings:
                    try:
                        text = file_content.decode(encoding)
                        decoded = True
                        logger.debug(f"Successfully decoded file {file_id} using {encoding}")
                        break
                    except (UnicodeDecodeError, LookupError):
                        continue

                if not decoded:
                    text = file_content.decode('utf-8', errors='replace')
                    logger.warning(f"Failed to decode file {file_id} with any encoding, using replacement")

            texts.append(text)

            # 添加文件来源信息到元数据
            source_metadata.append({
                "source": "file",
                "file_id": file_id,
                "filename": file_metadata.filename,
                "content_type": file_metadata.content_type,
                "file_size": file_metadata.file_size,
            })

        # 合并用户提供的元数据
        metadatas: Optional[List[Dict[str, Any]]] = None
        if request.metadatas is not None:
            if len(request.metadatas) != len(request.file_ids):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Length of metadatas ({len(request.metadatas)}) must match "
                          f"length of file_ids ({len(request.file_ids)})"
                )
            # 合并元数据
            for i, user_metadata in enumerate(request.metadatas):
                source_metadata[i].update(user_metadata)
            metadatas = source_metadata
        else:
            metadatas = source_metadata

        # 添加文档
        document_ids = await vector_db_service.add_documents(
            user_email=user_email,
            collection_name=request.collection_name,
            texts=texts,
            metadatas=metadatas,
            ids=request.ids,
        )

        return AddDocumentsResponse(document_ids=document_ids)

    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Failed to add documents: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to add documents: {str(e)}"
        )


@router.get("/documents/{document_id}", response_model=DocumentResponse)
async def get_document(
    collection_name: str,
    document_id: str,
    current_user: CurrentUser,
    vector_db_service: VectorDBServiceDep,
):
    """
    获取单个文档

    根据文档 ID 获取文档的详细信息。
    """
    try:
        user_email = current_user.email

        # 检查集合是否存在
        exists = await vector_db_service.collection_exists(user_email, collection_name)
        if not exists:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Collection '{collection_name}' not found"
            )

        doc = await vector_db_service.get_document(
            user_email=user_email,
            collection_name=collection_name,
            document_id=document_id,
        )

        if doc is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Document '{document_id}' not found"
            )

        return DocumentResponse(**doc)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get document: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get document: {str(e)}"
        )


# ==================== 向量搜索 ====================

@router.post("/search", response_model=SearchResponse)
async def search_documents(
    request: SearchRequest,
    current_user: CurrentUser,
    vector_db_service: VectorDBServiceDep,
):
    """
    向量相似度搜索

    使用查询文本在指定的集合中进行语义搜索，返回最相似的文档。

    - 查询文本会自动转换为向量
    - 返回结果按相似度得分降序排列
    - 可以使用 where 参数进行元数据过滤（例如：{"category": "tech"}）
    """
    try:
        user_email = current_user.email

        # 检查集合是否存在
        exists = await vector_db_service.collection_exists(
            user_email, request.collection_name
        )
        if not exists:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Collection '{request.collection_name}' not found"
            )

        results = await vector_db_service.search(
            user_email=user_email,
            collection_name=request.collection_name,
            query=request.query,
            n_results=request.n_results,
            where=request.where,
        )

        return SearchResponse(
            results=results,
            total=len(results)
        )

    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Failed to search documents: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to search documents: {str(e)}"
        )
