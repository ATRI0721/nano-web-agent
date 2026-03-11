import {
  getTools,
  getTool,
} from '@/apis/tool';
import type { Tool } from '@/types/tool';
import { useToolStore } from '@/stores/toolStore';

/**
 * Tool 服务
 * 封装 Tool 相关的 API 调用和业务逻辑
 */
export const toolService = {
  /**
   * 获取 Tool 列表
   */
  async fetchTools(): Promise<Tool[]> {
    const tools = await getTools();
    useToolStore.getState().setTools(tools);
    return tools;
  },

  /**
   * 获取 Tool 详情
   */
  async fetchTool(toolName: string): Promise<Tool> {
    const tool = await getTool(toolName);
    return tool;
  },

  /**
   * 根据名称查找 Tool
   */
  findToolByName(toolName: string): Tool | undefined {
    return useToolStore.getState().getToolByName(toolName);
  },

  /**
   * 获取所有 Tools
   */
  getAllTools(): Tool[] {
    return useToolStore.getState().tools;
  },

  /**
   * 添加 Tool（本地操作）
   */
  addTool(tool: Tool): void {
    useToolStore.getState().addTool(tool);
  },

  /**
   * 更新 Tool（本地操作）
   */
  updateTool(toolName: string, tool: Tool): void {
    useToolStore.getState().updateTool(toolName, tool);
  },

  /**
   * 删除 Tool（本地操作）
   */
  removeTool(toolName: string): void {
    useToolStore.getState().removeTool(toolName);
  },

  /**
   * 清空所有 Tool 数据
   */
  clearAll(): void {
    useToolStore.getState().clear();
  },

  /**
   * 初始化：加载所有 Tool 数据
   */
  async initialize(): Promise<void> {
    await this.fetchTools();
  },
};
