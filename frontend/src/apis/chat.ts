import type { ChatCompletionRequest, SSEEvent } from '@/types/conversation';

/**
 * 聊天模块 API
 */

// 聊天补全（流式）
export const chatCompletion = async (
  conversationId: string,
  data: ChatCompletionRequest,
  onEvent: (event: SSEEvent) => void,
  onError?: (error: Error) => void,
  onComplete?: () => void
): Promise<() => void> => {
  const token = localStorage.getItem('access_token');
  const baseURL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1';

  // Note: Since EventSource doesn't support custom headers, we use fetch with streaming
  const controller = new AbortController();

  const fetchStream = async () => {
    try {
      const response = await fetch(
        `${baseURL}/chat/completions?conversation_id=${conversationId}`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify(data),
          signal: controller.signal,
        }
      );

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const reader = response.body?.getReader();
      const decoder = new TextDecoder();

      if (!reader) {
        throw new Error('Response body is null');
      }

      let buffer = '';

      while (true) {
        const { done, value } = await reader.read();

        if (done) {
          onComplete?.();
          break;
        }

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop() || '';

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const data = line.slice(6);
            if (data === '[DONE]') {
              onComplete?.();
              return;
            }

            try {
              const event: SSEEvent = JSON.parse(data);
              onEvent(event);
            } catch (e) {
              console.error('Failed to parse SSE event:', e);
            }
          }
        }
      }
    } catch (error) {
      if ((error as Error).name !== 'AbortError') {
        onError?.(error as Error);
      }
    }
  };

  fetchStream();

  // Return cleanup function
  return () => {
    controller.abort();
  };
};
