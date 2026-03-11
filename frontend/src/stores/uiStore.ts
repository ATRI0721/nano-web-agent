import { create } from 'zustand';
import { setTheme as applyTheme, getTheme } from '@/utils/theme';
import type { ReactNode } from 'react';

export interface DialogOptions {
  title?: ReactNode;
  context: ReactNode;
  onCancel?: () => void;
  id?: string;
}

export interface TipOptions {
  message: string;
  type?: 'success' | 'error' | 'info' | 'warning';
  duration?: number;
}

interface UIState {
  // 全局 loading 状态
  isGlobalLoading: boolean;

  // 每个 conversation 的 loading 状态
  conversationLoadingStates: Record<string, boolean>;

  // 当前选择的 agent
  selectedAgent: string | null;

  // 当前选择的 context_builder
  selectedContextBuilder: string | null;

  // 主题设置
  theme: 'system' | 'light' | 'dark';

  // Dialog 栈结构
  dialogStack: DialogOptions[];

  // 全局唯一 Tip
  currentTip: TipOptions | null;

  // 设置全局 loading 状态
  setGlobalLoading: (isLoading: boolean) => void;

  // 设置某个 conversation 的 loading 状态
  setConversationLoading: (conversationId: string, isLoading: boolean) => void;

  // 获取某个 conversation 的 loading 状态
  getConversationLoading: (conversationId: string) => boolean;

  // 清除某个 conversation 的 loading 状态
  clearConversationLoading: (conversationId: string) => void;

  // 设置选择的 agent
  setSelectedAgent: (agentId: string | null) => void;

  // 设置选择的 context_builder
  setSelectedContextBuilder: (contextBuilderId: string | null) => void;

  // 设置主题
  setTheme: (theme: 'system' | 'light' | 'dark') => void;

  // 初始化主题
  initTheme: () => void;

  // 打开新弹窗：压栈
  pushDialog: (options: DialogOptions) => void;

  // 关闭弹窗：出栈
  popDialog: () => void;

  // 清空所有弹窗
  clearAllDialogs: () => void;

  // 显示 Tip（全局唯一）
  showTip: (options: TipOptions) => void;

  // 隐藏 Tip
  hideTip: () => void;
}

export const useUIStore = create<UIState>((set, get) => ({
  // 初始状态
  isGlobalLoading: false,
  conversationLoadingStates: {},
  selectedAgent: null,
  selectedContextBuilder: null,
  theme: 'system',
  dialogStack: [],
  currentTip: null,

  // 设置全局 loading 状态
  setGlobalLoading: (isLoading) => set({ isGlobalLoading: isLoading }),

  // 设置某个 conversation 的 loading 状态
  setConversationLoading: (conversationId, isLoading) =>
    set((state) => ({
      conversationLoadingStates: {
        ...state.conversationLoadingStates,
        [conversationId]: isLoading,
      },
    })),

  // 获取某个 conversation 的 loading 状态
  getConversationLoading: (conversationId) => {
    const state = get();
    return state.conversationLoadingStates[conversationId] || false;
  },

  // 清除某个 conversation 的 loading 状态
  clearConversationLoading: (conversationId) =>
    set((state) => {
      const newStates = { ...state.conversationLoadingStates };
      delete newStates[conversationId];
      return { conversationLoadingStates: newStates };
    }),

  // 设置选择的 agent
  setSelectedAgent: (agentId) => set({ selectedAgent: agentId }),

  // 设置选择的 context_builder
  setSelectedContextBuilder: (contextBuilderId) => set({ selectedContextBuilder: contextBuilderId }),

  // 设置主题
  setTheme: (theme) => {
    set({ theme });
    applyTheme(theme);
  },

  // 初始化主题
  initTheme: () => {
    const theme = getTheme();
    set({ theme });
  },

  // 打开新弹窗：将新弹窗推入数组末尾（栈顶）
  pushDialog: (options) => set((state) => ({
    dialogStack: [...state.dialogStack, { ...options, id: options.id || Date.now().toString() }],
  })),

  // 关闭弹窗：移除栈顶弹窗
  popDialog: () => set((state) => {
    const currentStack = state.dialogStack;
    if (currentStack.length === 0) return {};

    // 取出即将被关闭的弹窗
    const closingDialog = currentStack[currentStack.length - 1];

    // 执行它的 onCancel 回调
    if (closingDialog?.onCancel) {
      closingDialog.onCancel();
    }

    // 从数组中移除最后一个，剩下的数组就是新的栈（此时上一个弹窗会自动显示）
    return {
      dialogStack: currentStack.slice(0, -1)
    };
  }),

  // 清空所有弹窗
  clearAllDialogs: () => set({ dialogStack: [] }),

  // 显示 Tip（全局唯一）
  showTip: (options) => set({ currentTip: options }),

  // 隐藏 Tip
  hideTip: () => set({ currentTip: null }),
}));
