import { create } from 'zustand';
import type { Tool } from '@/types/tool';

interface ToolState {
  // 状态
  tools: Tool[];

  // 数据操作 - 纯同步操作
  setTools: (tools: Tool[]) => void;
  addTool: (tool: Tool) => void;
  updateTool: (toolName: string, tool: Tool) => void;
  removeTool: (toolName: string) => void;

  // 查询方法
  getToolByName: (toolName: string) => Tool | undefined;

  // 清空数据
  clear: () => void;
}

export const useToolStore = create<ToolState>((set, get) => ({
  // 初始状态
  tools: [],

  // 数据操作
  setTools: (tools) => set({ tools }),

  addTool: (tool) =>
    set((state) => ({
      tools: [...state.tools, tool],
    })),

  updateTool: (toolName, tool) =>
    set((state) => ({
      tools: state.tools.map((t) => (t.name === toolName ? tool : t)),
    })),

  removeTool: (toolName) =>
    set((state) => ({
      tools: state.tools.filter((t) => t.name !== toolName),
    })),

  // 查询方法
  getToolByName: (toolName) => {
    const { tools } = get();
    return tools.find((tool) => tool.name === toolName);
  },

  // 清空数据
  clear: () => set({ tools: [] }),
}));
