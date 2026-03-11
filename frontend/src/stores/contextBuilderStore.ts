import { create } from 'zustand';
import type { ContextBuilder } from '@/types/context';

interface ContextBuilderState {
  // 状态
  builtinContextBuilders: ContextBuilder[];
  customContextBuilders: ContextBuilder[];

  // 数据操作 - 纯同步操作
  setBuiltinContextBuilders: (builders: ContextBuilder[]) => void;
  setCustomContextBuilders: (builders: ContextBuilder[]) => void;
  addCustomContextBuilder: (builder: ContextBuilder) => void;
  updateCustomContextBuilder: (builderName: string, builder: ContextBuilder) => void;
  removeCustomContextBuilder: (builderName: string) => void;

  // 查询方法
  getAllContextBuilders: () => ContextBuilder[];
  getContextBuilderByName: (builderName: string) => ContextBuilder | undefined;
  getBuiltinContextBuilderByName: (builderName: string) => ContextBuilder | undefined;
  getCustomContextBuilderByName: (builderName: string) => ContextBuilder | undefined;

  // 清空数据
  clearBuiltinContextBuilders: () => void;
  clearCustomContextBuilders: () => void;
  clearAll: () => void;
}

export const useContextBuilderStore = create<ContextBuilderState>((set, get) => ({
  // 初始状态
  builtinContextBuilders: [],
  customContextBuilders: [],

  // 数据操作
  setBuiltinContextBuilders: (builders) => set({ builtinContextBuilders: builders }),
  setCustomContextBuilders: (builders) => set({ customContextBuilders: builders }),

  addCustomContextBuilder: (builder) =>
    set((state) => ({
      customContextBuilders: [...state.customContextBuilders, builder],
    })),

  updateCustomContextBuilder: (builderName, builder) =>
    set((state) => ({
      customContextBuilders: state.customContextBuilders.map((b) =>
        b.name === builderName ? builder : b
      ),
    })),

  removeCustomContextBuilder: (builderName) =>
    set((state) => ({
      customContextBuilders: state.customContextBuilders.filter(
        (b) => b.name !== builderName
      ),
    })),

  // 查询方法
  getAllContextBuilders: () => {
    const { builtinContextBuilders, customContextBuilders } = get();
    return [...builtinContextBuilders, ...customContextBuilders];
  },

  getContextBuilderByName: (builderName) => {
    if (!builderName) return undefined;

    const { builtinContextBuilders, customContextBuilders } = get();

    // 首先尝试直接匹配
    let builder = builtinContextBuilders.find((b) => b.name === builderName) ||
                  customContextBuilders.find((b) => b.name === builderName);

    // 如果没找到，检查是否是带前缀的 custom builder 名称
    if (!builder && builderName.includes(':')) {
      const prefixEnd = builderName.indexOf(':');
      const actualName = builderName.substring(prefixEnd + 1);
      builder = customContextBuilders.find((b) => b.name === actualName);
    }

    return builder;
  },

  getBuiltinContextBuilderByName: (builderName) => {
    const { builtinContextBuilders } = get();
    return builtinContextBuilders.find((b) => b.name === builderName);
  },

  getCustomContextBuilderByName: (builderName) => {
    const { customContextBuilders } = get();
    return customContextBuilders.find((b) => b.name === builderName);
  },

  // 清空数据
  clearBuiltinContextBuilders: () => set({ builtinContextBuilders: [] }),
  clearCustomContextBuilders: () => set({ customContextBuilders: [] }),
  clearAll: () => set({ builtinContextBuilders: [], customContextBuilders: [] }),
}));
