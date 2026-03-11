import { create } from 'zustand';
import type { Conversation, ConversationDetail, Message } from '@/types/conversation';

interface ConversationState {
  // 状态
  conversations: Conversation[];
  conversationDetails: Record<string, ConversationDetail>; // 会话详情字典
  currentConversationId: string | null; // 当前选中的会话ID
  isLoading: boolean;

  // 数据操作 - 纯同步操作
  setConversations: (conversations: Conversation[]) => void;
  setCurrentConversation: (conversationId: string | null) => void; // 设置当前会话ID
  setConversationDetail: (
    conversationId: string,
    detail: ConversationDetail,
  ) => void; // 设置会话详情
  addConversation: (conversation: ConversationDetail) => void;

  removeConversation: (conversationId: string) => void;

  updateConversation: (
    conversationId: string,
    updater: (conversation: Conversation) => Conversation,
  ) => void;

  appendMessage: (conversationId: string, message: Message) => void;
  updateMessage: (
    conversationId: string,
    messageId: string,
    updater: (message: Message) => Message
  ) => void;

  // 查询方法
  getConversationById: (conversationId: string) => Conversation | undefined;

  // 清空数据
  clearConversations: () => void;
}

export const useConversationStore = create<ConversationState>((set, get) => ({
  // 初始状态
  conversations: [],
  conversationDetails: {},
  currentConversationId: null,
  isLoading: false,

  // 设置会话列表
  setConversations: (conversations) => set({ conversations }),

  // 设置当前会话
  setCurrentConversation: (conversationId) => set({ currentConversationId: conversationId }),

  // 设置会话详情
  setConversationDetail: (conversationId, detail) =>
    set((state) => ({
      conversationDetails: {
        ...state.conversationDetails,
        [conversationId]: detail,
      },
    })),

  // 添加新会话
  addConversation: (conversation) =>
    set((state) => ({
      conversations: [...state.conversations, conversation],
      conversationDetails: {
        ...state.conversationDetails,
        [conversation.id]: conversation,
      },
    })),

  // 移除会话
  removeConversation: (conversationId) =>
    set((state) => {
      const newDetails = { ...state.conversationDetails };
      delete newDetails[conversationId];

      return {
        conversations: state.conversations.filter((c) => c.id !== conversationId),
        conversationDetails: newDetails,
        currentConversationId:
          state.currentConversationId === conversationId
            ? null
            : state.currentConversationId,
      };
    }),

  // 更新会话
  updateConversation: (conversationId, updater) =>
    set((state) => ({
      conversations: state.conversations.map((c) =>
        c.id === conversationId ? updater(c) : c
      ),
      conversationDetails: Object.entries(state.conversationDetails).reduce(
        (acc, [id, detail]) => ({
          ...acc,
          [id]:
            id === conversationId
              ? { ...detail, ...updater(detail) }
              : detail,
        }),
        {}
      ),
    })),

  // 添加消息到会话
  appendMessage: (conversationId, message) =>
    set((state) => {
      const existingDetail = state.conversationDetails[conversationId];
      if (!existingDetail) return state;

      return {
        conversationDetails: {
          ...state.conversationDetails,
          [conversationId]: {
            ...existingDetail,
            messages: [...existingDetail.messages, message],
          },
        },
      };
    }),

  // 更新会话中的消息
  updateMessage: (conversationId, messageId, updater) =>
    set((state) => {
      const existingDetail = state.conversationDetails[conversationId];
      if (!existingDetail) return state;

      return {
        conversationDetails: {
          ...state.conversationDetails,
          [conversationId]: {
            ...existingDetail,
            messages: existingDetail.messages.map((msg) =>
              msg.id === messageId ? updater(msg) : msg
            ),
          },
        },
      };
    }),

  // 根据 ID 获取会话
  getConversationById: (conversationId) => {
    const state = get();
    return state.conversations.find((c) => c.id === conversationId);
  },

  // 清空所有会话数据
  clearConversations: () =>
    set({
      conversations: [],
      conversationDetails: {},
      currentConversationId: null,
    }),
}));
