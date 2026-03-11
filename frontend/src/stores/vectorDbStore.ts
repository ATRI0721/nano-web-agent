import { create } from 'zustand';
import type { SearchResponse } from '@/types/vectorDb';

interface VectorDbState {
  // 状态
  collections: string[];
  collectionCounts: Record<string, number>;
  lastSearchResults: SearchResponse | null;

  // 集合操作
  setCollections: (collections: string[]) => void;
  addCollection: (collectionName: string) => void;
  removeCollection: (collectionName: string) => void;

  // 集合计数操作
  setCollectionCount: (collectionName: string, count: number) => void;
  setCollectionCounts: (counts: Record<string, number>) => void;

  // 搜索结果操作
  setLastSearchResults: (results: SearchResponse) => void;
  clearLastSearchResults: () => void;

  // 清空数据
  clearCollections: () => void;
  clearCollectionCounts: () => void;
  clearAll: () => void;

  // 查询方法
  collectionExists: (collectionName: string) => boolean;
  getCollectionCount: (collectionName: string) => number;
}

export const useVectorDbStore = create<VectorDbState>((set, get) => ({
  // 初始状态
  collections: [],
  collectionCounts: {},
  lastSearchResults: null,

  // 集合操作
  setCollections: (collections) => set({ collections }),

  addCollection: (collectionName) =>
    set((state) => {
      // 避免重复添加
      if (state.collections.includes(collectionName)) {
        return state;
      }
      return {
        collections: [...state.collections, collectionName],
      };
    }),

  removeCollection: (collectionName) =>
    set((state) => {
      const newCollections = state.collections.filter(
        (c) => c !== collectionName
      );
      const newCounts = { ...state.collectionCounts };
      delete newCounts[collectionName];

      return {
        collections: newCollections,
        collectionCounts: newCounts,
      };
    }),

  // 集合计数操作
  setCollectionCount: (collectionName, count) =>
    set((state) => ({
      collectionCounts: {
        ...state.collectionCounts,
        [collectionName]: count,
      },
    })),

  setCollectionCounts: (counts) => set({ collectionCounts: counts }),

  // 搜索结果操作
  setLastSearchResults: (results) => set({ lastSearchResults: results }),

  clearLastSearchResults: () => set({ lastSearchResults: null }),

  // 清空数据
  clearCollections: () =>
    set({
      collections: [],
      collectionCounts: {},
    }),

  clearCollectionCounts: () => set({ collectionCounts: {} }),

  clearAll: () =>
    set({
      collections: [],
      collectionCounts: {},
      lastSearchResults: null,
    }),

  // 查询方法
  collectionExists: (collectionName) => {
    const { collections } = get();
    return collections.includes(collectionName);
  },

  getCollectionCount: (collectionName) => {
    const { collectionCounts } = get();
    return collectionCounts[collectionName] || 0;
  },
}));
