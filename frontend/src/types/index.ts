// 导出所有类型定义
export * from './agent';
export * from './tool';
export * from './context';
export * from './conversation';
export * from './auth';
export * from './skill';
export * from './file';
export * from './vectorDb';

// 兼容旧版本 - 重新导出常用类型
export type { ToolResult, ToolCall, Message, Conversation } from './conversation';
export type { Agent } from './agent';

// 旧的 ChatRequest 和 ChatResponse 接口保留以兼容
export interface ChatRequest {
  agentId: string;
  message: string;
  conversationId?: string;
}

export interface ChatResponse {
  message: import('./conversation').Message;
  conversationId: string;
}
