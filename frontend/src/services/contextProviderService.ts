import {
  getContextProviders,
  getContextProvider,
} from '@/apis/contextProvider';
import type {
  ContextProvider,
  ContextProviderListResponse,
} from '@/types/context';
import { useContextProviderStore } from '@/stores/contextProviderStore';

/**
 * Context Provider 服务
 * 封装 Context Provider 相关的 API 调用和业务逻辑
 */
export const contextProviderService = {
  /**
   * 获取 Context Provider 列表
   */
  async fetchContextProviders(): Promise<ContextProviderListResponse[]> {
    const providers = await getContextProviders();
    useContextProviderStore.getState().setContextProviders(providers);
    return providers;
  },

  /**
   * 获取 Context Provider 详情
   */
  async fetchContextProvider(providerName: string): Promise<ContextProvider> {
    const provider = await getContextProvider(providerName);
    return provider;
  },

  /**
   * 根据名称查找 Context Provider
   */
  findContextProviderByName(providerName: string): ContextProviderListResponse | undefined {
    return useContextProviderStore.getState().getContextProviderByName(providerName);
  },

  /**
   * 获取所有 Context Provider
   */
  getAllContextProviders(): ContextProviderListResponse[] {
    return useContextProviderStore.getState().contextProviders;
  },

  /**
   * 清空所有 Context Provider 数据
   */
  clearAll(): void {
    useContextProviderStore.getState().clear();
  },

  /**
   * 初始化：加载所有 Context Provider 数据
   */
  async initialize(): Promise<void> {
    await this.fetchContextProviders();
  },
};
