import {
  getConversations,
  getConversation,
  createConversation,
  deleteConversation,
  updateConversationTitle,
  deleteAllConversations,
} from '@/apis/conversation';
import type {
  Conversation,
  ConversationDetail,
  CreateConversationRequest,
  UpdateConversationTitleRequest,
} from '@/types/conversation';
import { useConversationStore } from '@/stores/conversationStore';

/**
 * 会话服务
 * 封装会话相关的 API 调用和业务逻辑
 */
export const conversationService = {
  /**
   * 获取会话列表
   */
  async fetchConversations(): Promise<Conversation[]> {
    const conversations = await getConversations();
    useConversationStore.getState().setConversations(conversations);
    return conversations;
  },

  /**
   * 获取会话详情
   */
  async fetchConversationDetail(
    conversationId: string
  ): Promise<ConversationDetail> {
    const detail = await getConversation(conversationId);
    useConversationStore.getState().setConversationDetail(conversationId, detail);
    return detail;
  },

  /**
   * 创建新会话
   */
  async createConversation(
    data: CreateConversationRequest
  ): Promise<ConversationDetail> {
    const conversation = await createConversation(data);

    // 获取完整的会话详情
    const detail = await this.fetchConversationDetail(conversation.id);

    // 添加到 store
    useConversationStore.getState().addConversation(detail);

    // 设置为当前会话
    useConversationStore.getState().setCurrentConversation(conversation.id);

    return detail;
  },

  /**
   * 删除会话
   */
  async deleteConversation(conversationId: string): Promise<void> {
    await deleteConversation(conversationId);
    useConversationStore.getState().removeConversation(conversationId);
  },

  /**
   * 更新会话标题
   */
  async updateConversationTitle(
    conversationId: string,
    title: string
  ): Promise<Conversation> {
    const data: UpdateConversationTitleRequest = {
      conversation: { title },
    };
    const updated = await updateConversationTitle(conversationId, data);

    // 更新 store 中的会话信息
    useConversationStore.getState().updateConversation(conversationId, () => updated);

    return updated;
  },

  /**
   * 切换当前会话
   */
  async switchConversation(conversationId: string | null): Promise<void> {
    useConversationStore.getState().setCurrentConversation(conversationId);

    // 如果切换到新会话，加载会话详情
    if (conversationId) {
      const existingDetail = useConversationStore.getState().conversationDetails[conversationId];
      if (!existingDetail) {
        await this.fetchConversationDetail(conversationId);
      }
    }
  },

  /**
   * 清空所有会话数据
   */
  async clearAll(): Promise<void> {
    await deleteAllConversations();
    useConversationStore.getState().clearConversations();
  },

  /**
   * 初始化：加载会话列表
   */
  async initialize(): Promise<void> {
    await this.fetchConversations();
  },
};
