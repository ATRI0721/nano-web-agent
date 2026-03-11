import { create } from 'zustand';
import type { ContextProviderListResponse } from '@/types/context';

interface ContextProviderState {
  // 状态
  contextProviders: ContextProviderListResponse[];

  // 数据操作 - 纯同步操作
  setContextProviders: (providers: ContextProviderListResponse[]) => void;
  addContextProvider: (provider: ContextProviderListResponse) => void;
  updateContextProvider: (providerName: string, provider: ContextProviderListResponse) => void;
  removeContextProvider: (providerName: string) => void;

  // 查询方法
  getContextProviderByName: (providerName: string) => ContextProviderListResponse | undefined;

  // 清空数据
  clear: () => void;
}

export const useContextProviderStore = create<ContextProviderState>((set, get) => ({
  // 初始状态
  contextProviders: [],

  // 数据操作
  setContextProviders: (providers) => set({ contextProviders: providers }),

  addContextProvider: (provider) =>
    set((state) => ({
      contextProviders: [...state.contextProviders, provider],
    })),

  updateContextProvider: (providerName, provider) =>
    set((state) => ({
      contextProviders: state.contextProviders.map((p) =>
        p.name === providerName ? provider : p
      ),
    })),

  removeContextProvider: (providerName) =>
    set((state) => ({
      contextProviders: state.contextProviders.filter((p) => p.name !== providerName),
    })),

  // 查询方法
  getContextProviderByName: (providerName) => {
    const { contextProviders } = get();
    return contextProviders.find((provider) => provider.name === providerName);
  },

  // 清空数据
  clear: () => set({ contextProviders: [] }),
}));
