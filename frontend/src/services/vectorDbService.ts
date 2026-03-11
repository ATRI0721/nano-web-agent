import {
  createCollection,
  deleteCollection,
  listCollections,
  countDocuments,
  addFileWithChunking,
  addDocuments,
  getDocument,
  searchDocuments,
} from '@/apis/vectorDb';
import type {
  CreateCollectionRequest,
  DeleteCollectionRequest,
  AddFileWithChunkingRequest,
  AddFileWithChunkingResponse,
  AddDocumentsRequest,
  AddDocumentsResponse,
  DocumentResponse,
  SearchRequest,
  SearchResponse,
  BaseResponse,
  ChunkerType,
} from '@/types/vectorDb';
import { useVectorDbStore } from '@/stores/vectorDbStore';

/**
 * 向量数据库服务
 * 封装向量数据库相关的 API 调用和业务逻辑
 */
export const vectorDbService = {
  // ==================== 集合管理 ====================

  /**
   * 创建向量数据库集合
   */
  async createCollection(
    request: CreateCollectionRequest
  ): Promise<BaseResponse> {
    const response = await createCollection(request);

    // 添加到 store
    useVectorDbStore.getState().addCollection(request.collection_name);

    return response;
  },

  /**
   * 删除向量数据库集合
   */
  async deleteCollection(
    request: DeleteCollectionRequest
  ): Promise<BaseResponse> {
    const response = await deleteCollection(request);

    // 从 store 中移除
    useVectorDbStore.getState().removeCollection(request.collection_name);

    return response;
  },

  /**
   * 获取所有集合列表
   */
  async fetchCollections(): Promise<string[]> {
    const response = await listCollections();

    // 更新 store
    useVectorDbStore.getState().setCollections(response.collections);

    return response.collections;
  },

  /**
   * 统计集合文档数量
   */
  async fetchCollectionCount(
    collectionName: string
  ): Promise<number> {
    const response = await countDocuments(collectionName);

    // 更新 store 中的计数
    useVectorDbStore.getState().setCollectionCount(collectionName, response.count);

    return response.count;
  },

  /**
   * 获取所有集合的文档数量
   */
  async fetchAllCollectionCounts(): Promise<Record<string, number>> {
    const collections = useVectorDbStore.getState().collections;
    const counts: Record<string, number> = {};

    await Promise.all(
      collections.map(async (collectionName) => {
        try {
          const count = await this.fetchCollectionCount(collectionName);
          counts[collectionName] = count;
        } catch (error) {
          console.error(`Failed to fetch count for ${collectionName}:`, error);
          counts[collectionName] = 0;
        }
      })
    );

    // 更新 store
    useVectorDbStore.getState().setCollectionCounts(counts);

    return counts;
  },

  // ==================== 文档管理 ====================

  /**
   * 添加文件到集合（带智能分块）
   * 推荐用于大文件，可以提高检索精度
   */
  async addFileWithChunking(
    request: AddFileWithChunkingRequest
  ): Promise<AddFileWithChunkingResponse> {
    const response = await addFileWithChunking(request);

    // 更新集合计数
    await this.fetchCollectionCount(request.collection_name);

    return response;
  },

  /**
   * 添加文件到集合（带智能分块）- 简化版本
   */
  async addFileWithChunkingSimple(
    collectionName: string,
    fileId: string,
    chunkerType?: ChunkerType,
    chunkSize?: number,
    chunkOverlap?: number,
    metadata?: Record<string, any>
  ): Promise<AddFileWithChunkingResponse> {
    return this.addFileWithChunking({
      collection_name: collectionName,
      file_id: fileId,
      chunker_type: chunkerType,
      chunk_size: chunkSize,
      chunk_overlap: chunkOverlap,
      metadata,
    });
  },

  /**
   * 添加文件到集合（完整文档）
   * 适用于小文件，文件作为完整文档存储
   */
  async addDocuments(
    request: AddDocumentsRequest
  ): Promise<AddDocumentsResponse> {
    const response = await addDocuments(request);

    // 更新集合计数
    await this.fetchCollectionCount(request.collection_name);

    return response;
  },

  /**
   * 从文件 ID 添加完整文档到集合
   */
  async addDocumentsFromFileIds(
    collectionName: string,
    fileIds: string[],
    metadatas?: Record<string, any>[]
  ): Promise<AddDocumentsResponse> {
    return this.addDocuments({
      collection_name: collectionName,
      file_ids: fileIds,
      metadatas: metadatas as any,
    });
  },

  /**
   * 获取单个文档
   */
  async fetchDocument(
    collectionName: string,
    documentId: string
  ): Promise<DocumentResponse> {
    return getDocument(collectionName, documentId);
  },

  // ==================== 向量搜索 ====================

  /**
   * 向量相似度搜索
   */
  async search(request: SearchRequest): Promise<SearchResponse> {
    const response = await searchDocuments(request);

    // 更新 store 中的最近搜索
    useVectorDbStore.getState().setLastSearchResults(response);

    return response;
  },

  /**
   * 简化搜索：使用默认参数
   */
  async simpleSearch(
    collectionName: string,
    query: string,
    nResults: number = 10
  ): Promise<SearchResponse> {
    return this.search({
      collection_name: collectionName,
      query,
      n_results: nResults,
    });
  },

  // ==================== 查询方法 ====================

  /**
   * 获取所有集合
   */
  getAllCollections(): string[] {
    return useVectorDbStore.getState().collections;
  },

  /**
   * 检查集合是否存在
   */
  collectionExists(collectionName: string): boolean {
    return useVectorDbStore.getState().collections.includes(collectionName);
  },

  /**
   * 获取集合文档数量
   */
  getCollectionCount(collectionName: string): number {
    return useVectorDbStore.getState().collectionCounts[collectionName] || 0;
  },

  /**
   * 获取所有集合计数
   */
  getAllCollectionCounts(): Record<string, number> {
    return useVectorDbStore.getState().collectionCounts;
  },

  /**
   * 获取最近搜索结果
   */
  getLastSearchResults(): SearchResponse | null {
    return useVectorDbStore.getState().lastSearchResults;
  },

  /**
   * 检查是否有集合
   */
  hasCollections(): boolean {
    return useVectorDbStore.getState().collections.length > 0;
  },

  /**
   * 获取集合数量
   */
  getCollectionsCount(): number {
    return useVectorDbStore.getState().collections.length;
  },

  // ==================== 清理方法 ====================

  /**
   * 清空所有数据
   */
  clearAll(): void {
    useVectorDbStore.getState().clearAll();
  },

  /**
   * 清空集合列表
   */
  clearCollections(): void {
    useVectorDbStore.getState().clearCollections();
  },

  /**
   * 清空搜索结果
   */
  clearSearchResults(): void {
    useVectorDbStore.getState().clearLastSearchResults();
  },

  // ==================== 初始化 ====================

  /**
   * 初始化：加载所有集合
   */
  async initialize(): Promise<void> {
    await this.fetchCollections();
    await this.fetchAllCollectionCounts();
  },
};
