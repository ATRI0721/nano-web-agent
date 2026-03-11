import api from './api';
import type {
  Agent,
  CreateAgentRequest,
  UpdateAgentRequest,
} from '@/types/agent';

/**
 * Agent 模块 API
 */

// 获取内置 Agent 列表
export const getBuiltinAgents = async (): Promise<Agent[]> => {
  const response = await api.get<Agent[]>('/agent/list');
  return response.data;
};

// 获取内置 Agent 详情
export const getBuiltinAgent = async (agentName: string): Promise<Agent> => {
  const response = await api.get<Agent>(`/agent/builtin/${agentName}`);
  return response.data;
};

// 获取自定义 Agent 列表
export const getCustomAgents = async (): Promise<Agent[]> => {
  const response = await api.get<Agent[]>('/agent/my');
  return response.data;
};

// 获取自定义 Agent 详情
export const getCustomAgent = async (agentName: string): Promise<Agent> => {
  const response = await api.get<Agent>(`/agent/my/${agentName}`);
  return response.data;
};

// 创建自定义 Agent
export const createAgent = async (
  data: CreateAgentRequest
): Promise<Agent> => {
  const response = await api.post<Agent>('/agent/my', data);
  return response.data;
};

// 更新自定义 Agent
export const updateAgent = async (
  agentName: string,
  data: UpdateAgentRequest
): Promise<Agent> => {
  const response = await api.put<Agent>(`/agent/my/${agentName}`, data);
  return response.data;
};

// 删除自定义 Agent
export const deleteAgent = async (
  agentName: string
): Promise<{ detail: string }> => {
  const response = await api.delete<{ detail: string }>(
    `/agent/my/${agentName}`
  );
  return response.data;
};
