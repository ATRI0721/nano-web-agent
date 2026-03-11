import api from './api';
import type {
  Conversation,
  ConversationDetail,
  CreateConversationRequest,
  UpdateConversationTitleRequest,
} from '@/types/conversation';

/**
 * 会话模块 API
 */

// 获取会话列表
export const getConversations = async (): Promise<Conversation[]> => {
  const response = await api.get<Conversation[]>('/conversations/');
  return response.data;
};

// 获取会话详情
export const getConversation = async (
  conversationId: string
): Promise<ConversationDetail> => {
  const response = await api.get<ConversationDetail>(
    `/conversations/${conversationId}`
  );
  return response.data;
};

// 创建会话
export const createConversation = async (
  data: CreateConversationRequest
): Promise<Conversation> => {
  const response = await api.post<Conversation>('/conversations/', data);
  return response.data;
};

// 删除会话
export const deleteConversation = async (
  conversationId: string
): Promise<{ detail: string }> => {
  const response = await api.delete<{ detail: string }>(
    `/conversations/${conversationId}`
  );
  return response.data;
};

// 删除所有会话
export const deleteAllConversations = async (): Promise<{ detail: string }> => {
  const response = await api.delete<{ detail: string }>(
    `/conversations/`
  );
  return response.data;
};

// 更新会话标题
export const updateConversationTitle = async (
  conversationId: string,
  data: UpdateConversationTitleRequest
): Promise<Conversation> => {
  const response = await api.patch<Conversation>(
    `/conversations/${conversationId}/title`,
    data
  );
  return response.data;
};
