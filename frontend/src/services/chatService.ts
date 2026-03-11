import { chatCompletion } from '@/apis/chat';
import type { SSEEvent, Message, SSEToolCall, SSEToolResult } from '@/types/conversation';
import { useConversationStore } from '@/stores/conversationStore';
import { useUIStore } from '@/stores/uiStore';

/**
 * 聊天服务
 * 封装聊天相关的 API 调用和业务逻辑
 */

export interface ChatMessageOptions {
  onMessageStart?: (aiMessageId: string) => void;
  onMessageChunk?: (content: string) => void;
  onToolCall?: (toolCalls: SSEToolCall[]) => void;
  onToolResult?: (toolResults: SSEToolResult[]) => void;
  onError?: (error: Error) => void;
  onComplete?: () => void;
}

export interface SendMessageOptions {
  attachments?: string[]; // 附件文件ID列表
}

export const chatService = {
  /**
   * 发送聊天消息并处理流式响应
   */
  async sendMessage(
    conversationId: string,
    content: string,
    sendMessageOptions: SendMessageOptions = {},
    options: ChatMessageOptions = {}
  ): Promise<() => void> {
    const {
      onMessageStart,
      onMessageChunk,
      onToolCall,
      onToolResult,
      onError,
      onComplete,
    } = options;

    const { attachments } = sendMessageOptions;

    // 设置 loading 状态
    useUIStore.getState().setConversationLoading(conversationId, true);

    // 存储当前 AI 消息的内容和状态
    let currentAiMessageId: string | null = null;
    let currentContent = '';
    let isStreaming = false;
    let messageCount = 0; // 记录 AI 消息数量

    // 清理函数
    const cleanup = () => {
      // 取消 loading 状态
      useUIStore.getState().setConversationLoading(conversationId, false);

      // 如果有正在流式传输的消息，确保更新为完成状态
      if (currentAiMessageId && isStreaming) {
        useConversationStore.getState().updateMessage(
          conversationId,
          currentAiMessageId,
          (msg) => ({
            ...msg,
            content: currentContent,
          })
        );
      }
    };

    // 调用 API
    const cancelStreamPromise = chatCompletion(
      conversationId,
      {
        message_content: content,
        ...(attachments && attachments.length > 0 && { attachments }),
      },
      // 处理 SSE 事件
      (event: SSEEvent) => {
        switch (event.type) {
          case 'init': {
            // 初始化事件
            const userMessage: Message = {
              id: event.user_message_id,
              role: 'user',
              content,
              ...(attachments && attachments.length > 0 && { attachments }),
            };
            useConversationStore.getState().appendMessage(conversationId, userMessage);
            break;
          }

          case 'start': {
            // 新的 AI 消息开始（一次请求可能有多条 AI 消息）
            messageCount++;
            currentAiMessageId = event.ai_message_id;
            currentContent = ''; // 重置内容
            isStreaming = true;

            const aiMessage: Message = {
              id: event.ai_message_id,
              role: 'assistant',
              content: '',
            };
            useConversationStore.getState().appendMessage(conversationId, aiMessage);

            onMessageStart?.(event.ai_message_id);
            break;
          }

          case 'message': {
            // 接收到消息内容片段
            if (currentAiMessageId) {
              currentContent += event.content;

              useConversationStore.getState().updateMessage(
                conversationId,
                currentAiMessageId,
                (msg) => ({
                  ...msg,
                  content: currentContent,
                })
              );

              onMessageChunk?.(event.content);
            }
            break;
          }

          case 'tool_call': {
            // 工具调用
            if (currentAiMessageId) {
              const toolCalls = event.tool_calls.map((tc) => ({
                id: tc.id,
                name: tc.name,
                arguments: JSON.stringify(tc.arguments),
                status: 'pending' as const,
              }));

              useConversationStore.getState().updateMessage(
                conversationId,
                currentAiMessageId,
                (msg) => ({
                  ...msg,
                  tool_calls: [...(msg.tool_calls || []), ...toolCalls],
                })
              );

              onToolCall?.(event.tool_calls);
            }
            break;
          }

          case 'tool_result': {
            // 工具调用结果
            if (currentAiMessageId) {
              const toolResults = event.tool_results;

              toolResults.forEach((result) => {
                if (currentAiMessageId) {
                  useConversationStore.getState().updateMessage(
                    conversationId,
                    currentAiMessageId,
                    (msg) => ({
                      ...msg,
                      tool_calls: msg.tool_calls?.map((tc) =>
                        tc.id === result.id
                          ? {
                              ...tc,
                              status: result.success ? 'completed' : 'failed',
                              tool_result: {
                                id: result.id,
                                content: result.result ?? '',
                              },
                            }
                          : tc
                      ),
                    })
                  );
                }
              });

              onToolResult?.(event.tool_results);
            }
            break;
          }

          case 'done': {
            // 完成
            isStreaming = false;
            useUIStore.getState().setConversationLoading(conversationId, false);
            break;
          }

          case 'error': {
            // 错误
            isStreaming = false;
            useUIStore.getState().setConversationLoading(conversationId, false);
            const error = new Error(event.message);
            onError?.(error);
            break;
          }
        }
      },
      // 错误回调
      (error: Error) => {
        isStreaming = false;
        useUIStore.getState().setConversationLoading(conversationId, false);
        onError?.(error);
      },
      // 完成回调
      () => {
        isStreaming = false;
        useUIStore.getState().setConversationLoading(conversationId, false);
        cleanup();
        onComplete?.();
      }
    );

    // 返回取消函数
    return async () => {
      cleanup();
      const cancelStream = await cancelStreamPromise;
      cancelStream();
    };
  },

  /**
   * 停止当前聊天流
   */
  stopChat(cancelFn: (() => void) | null): void {
    if (cancelFn) {
      cancelFn();
    }
  },
};
