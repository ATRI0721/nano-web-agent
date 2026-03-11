/**
 * 向量数据库相关类型定义
 */

/**
 * 基础响应
 */
export interface BaseResponse {
  success: boolean;
  message: string;
}

/**
 * 创建集合请求
 */
export interface CreateCollectionRequest {
  collection_name: string;
}

/**
 * 删除集合请求
 */
export interface DeleteCollectionRequest {
  collection_name: string;
}

/**
 * 集合列表响应
 */
export interface CollectionListResponse {
  collections: string[];
}

/**
 * 集合文档数量响应
 */
export interface CollectionCountResponse {
  collection_name: string;
  count: number;
}

/**
 * 文档元数据
 */
export interface DocumentMetadata {
  source?: 'file' | 'text';
  file_id?: string;
  filename?: string;
  content_type?: string;
  file_size?: number;
  chunk_index?: number;
  total_chunks?: number;
  [key: string]: any;
}

/**
 * 文档
 */
export interface Document {
  id: string;
  text: string;
  metadata: DocumentMetadata;
}

/**
 * 分块类型
 */
export type ChunkerType = 'sentence' | 'paragraph' | 'character';

/**
 * 添加文件（带分块）请求
 */
export interface AddFileWithChunkingRequest {
  collection_name: string;
  file_id: string;
  chunker_type?: ChunkerType;
  chunk_size?: number;
  chunk_overlap?: number;
  metadata?: Record<string, any>;
}

/**
 * 添加文件（带分块）响应
 */
export interface AddFileWithChunkingResponse {
  document_ids: string[];
  total_chunks: number;
  chunker_type: ChunkerType;
}

/**
 * 添加文档请求（完整文件）
 */
export interface AddDocumentsRequest {
  collection_name: string;
  file_ids: string[];
  metadatas?: DocumentMetadata[];
  ids?: string[];
}

/**
 * 添加文档响应
 */
export interface AddDocumentsResponse {
  document_ids: string[];
}

/**
 * 文档响应
 */
export interface DocumentResponse extends Document {}

/**
 * 搜索结果项
 */
export interface SearchResultItem {
  id: string;
  text: string;
  metadata: DocumentMetadata;
  score: number;
}

/**
 * 搜索请求
 */
export interface SearchRequest {
  collection_name: string;
  query: string;
  n_results?: number;
  where?: Record<string, any>;
}

/**
 * 搜索响应
 */
export interface SearchResponse {
  results: SearchResultItem[];
  total: number;
}
