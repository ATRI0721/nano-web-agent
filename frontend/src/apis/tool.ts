import api from './api';
import type { Tool } from '@/types/tool';

/**
 * 工具模块 API
 */

// 获取工具列表
export const getTools = async (): Promise<Tool[]> => {
  const response = await api.get<Tool[]>('/tool/list');
  return response.data;
};

// 获取工具详情
export const getTool = async (toolName: string): Promise<Tool> => {
  const response = await api.get<Tool>(`/tool/${toolName}`);
  return response.data;
};
