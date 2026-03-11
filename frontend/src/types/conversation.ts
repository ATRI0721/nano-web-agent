// Conversation 相关类型定义
export interface Conversation {
  id: string;
  title: string;
  agent_name: string;
  context_builder_name: string;
  meta: Record<string, any>;
  created_at: string;
  updated_at: string;
}

export interface ConversationDetail extends Conversation {
  messages: Message[];
}

export interface Message {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  tool_calls?: ToolCall[];
  attachments?: string[]; // 附件文件ID列表
}

export interface ToolCall {
  id: string;
  name: string;
  arguments: string;
  status?: 'pending' | 'completed' | 'failed';
  tool_result?: ToolResult;
}

export interface ToolResult {
  id: string;
  content: string;
}

export interface CreateConversationRequest {
  conversation: {
    title: string;
    agent_name: string;
    context_builder_name: string;
    meta?: Record<string, any>;
  };
}

export interface UpdateConversationTitleRequest {
  conversation: {
    title: string;
  };
}

export interface ChatCompletionRequest {
  message_content: string;
  attachments?: string[]; // 附件文件ID列表
}

// SSE 事件类型
export interface SSEInitEvent {
  type: 'init';
  conversation_id: string;
  user_message_id: string;
}

export interface SSEStartEvent {
  type: 'start';
  ai_message_id: string;
  conversation_id: string;
  done: boolean;
}

export interface SSEMessageEvent {
  type: 'message';
  content: string;
  done: boolean;
}

export interface SSEToolCallEvent {
  type: 'tool_call';
  tool_calls: SSEToolCall[];
  done: boolean;
}

export interface SSEToolCall {
  id: string;
  name: string;
  arguments: Record<string, any>;
}

export interface SSEToolResultEvent {
  type: 'tool_result';
  tool_results: SSEToolResult[];
  done: boolean;
}

export interface SSEToolResult {
  id: string;
  name: string;
  result: string;
  success: boolean;
  error: string | null;
}

export interface SSEDoneEvent {
  type: 'done';
  content: '';
}

export interface SSEErrorEvent {
  type: 'error';
  message: string;
}

export type SSEEvent =
  | SSEInitEvent
  | SSEStartEvent
  | SSEMessageEvent
  | SSEToolCallEvent
  | SSEToolResultEvent
  | SSEDoneEvent
  | SSEErrorEvent;
