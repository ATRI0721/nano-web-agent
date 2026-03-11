import api from './api';
import type {
  CreateCollectionRequest,
  DeleteCollectionRequest,
  CollectionListResponse,
  CollectionCountResponse,
  AddFileWithChunkingRequest,
  AddFileWithChunkingResponse,
  AddDocumentsRequest,
  AddDocumentsResponse,
  DocumentResponse,
  SearchRequest,
  SearchResponse,
  BaseResponse,
} from '@/types/vectorDb';

/**
 * 向量数据库模块 API
 */

// ==================== 集合管理 ====================

/**
 * 创建向量数据库集合
 */
export const createCollection = async (
  request: CreateCollectionRequest
): Promise<BaseResponse> => {
  const response = await api.post<BaseResponse>('/vector-db/collections', request);
  return response.data;
};

/**
 * 删除向量数据库集合
 */
export const deleteCollection = async (
  request: DeleteCollectionRequest
): Promise<BaseResponse> => {
  const response = await api.delete<BaseResponse>('/vector-db/collections', {
    data: request,
  });
  return response.data;
};

/**
 * 列出所有集合
 */
export const listCollections = async (): Promise<CollectionListResponse> => {
  const response = await api.get<CollectionListResponse>('/vector-db/collections');
  return response.data;
};

/**
 * 统计集合文档数量
 */
export const countDocuments = async (
  collectionName: string
): Promise<CollectionCountResponse> => {
  const response = await api.get<CollectionCountResponse>(
    `/vector-db/collections/${collectionName}/count`
  );
  return response.data;
};

// ==================== 文档管理 ====================

/**
 * 添加文件到集合（带智能分块）
 */
export const addFileWithChunking = async (
  request: AddFileWithChunkingRequest
): Promise<AddFileWithChunkingResponse> => {
  const response = await api.post<AddFileWithChunkingResponse>(
    '/vector-db/documents/file-with-chunking',
    request
  );
  return response.data;
};

/**
 * 添加文件到集合（完整文档）
 */
export const addDocuments = async (
  request: AddDocumentsRequest
): Promise<AddDocumentsResponse> => {
  const response = await api.post<AddDocumentsResponse>(
    '/vector-db/documents',
    request
  );
  return response.data;
};

/**
 * 获取单个文档
 */
export const getDocument = async (
  collectionName: string,
  documentId: string
): Promise<DocumentResponse> => {
  const response = await api.get<DocumentResponse>(
    `/vector-db/documents/${documentId}`,
    {
      params: { collection_name: collectionName },
    }
  );
  return response.data;
};

// ==================== 向量搜索 ====================

/**
 * 向量相似度搜索
 */
export const searchDocuments = async (
  request: SearchRequest
): Promise<SearchResponse> => {
  const response = await api.post<SearchResponse>(
    '/vector-db/search',
    request
  );
  return response.data;
};
