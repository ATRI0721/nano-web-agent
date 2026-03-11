import { create } from 'zustand';
import type { Agent } from '@/types/agent';

interface AgentState {
  // 状态
  builtinAgents: Agent[];
  customAgents: Agent[];

  // 数据操作 - 纯同步操作
  setBuiltinAgents: (agents: Agent[]) => void;
  setCustomAgents: (agents: Agent[]) => void;
  addCustomAgent: (agent: Agent) => void;
  updateCustomAgent: (agentName: string, agent: Agent) => void;
  removeCustomAgent: (agentName: string) => void;

  // 查询方法
  getAllAgents: () => Agent[];
  getAgentByName: (agentName: string) => Agent | undefined;
  getBuiltinAgentByName: (agentName: string) => Agent | undefined;
  getCustomAgentByName: (agentName: string) => Agent | undefined;

  // 清空数据
  clearBuiltinAgents: () => void;
  clearCustomAgents: () => void;
  clearAll: () => void;
}

export const useAgentStore = create<AgentState>((set, get) => ({
  // 初始状态
  builtinAgents: [],
  customAgents: [],

  // 数据操作
  setBuiltinAgents: (agents) => set({ builtinAgents: agents }),
  setCustomAgents: (agents) => set({ customAgents: agents }),

  addCustomAgent: (agent) =>
    set((state) => ({
      customAgents: [...state.customAgents, agent],
    })),

  updateCustomAgent: (agentName, agent) =>
    set((state) => ({
      customAgents: state.customAgents.map((a) =>
        a.name === agentName ? agent : a
      ),
    })),

  removeCustomAgent: (agentName) =>
    set((state) => ({
      customAgents: state.customAgents.filter((a) => a.name !== agentName),
    })),

  // 查询方法
  getAllAgents: () => {
    const { builtinAgents, customAgents } = get();
    return [...builtinAgents, ...customAgents];
  },

  getAgentByName: (agentName) => {
    if (!agentName) return undefined;

    const { builtinAgents, customAgents } = get();

    // 首先尝试直接匹配
    let agent = builtinAgents.find((a) => a.name === agentName) ||
               customAgents.find((a) => a.name === agentName);

    // 如果没找到，检查是否是带前缀的 custom agent 名称
    if (!agent && agentName.includes(':')) {
      const prefixEnd = agentName.indexOf(':');
      const actualName = agentName.substring(prefixEnd + 1);
      agent = customAgents.find((a) => a.name === actualName);
    }

    return agent;
  },

  getBuiltinAgentByName: (agentName) => {
    const { builtinAgents } = get();
    return builtinAgents.find((a) => a.name === agentName);
  },

  getCustomAgentByName: (agentName) => {
    const { customAgents } = get();
    return customAgents.find((a) => a.name === agentName);
  },

  // 清空数据
  clearBuiltinAgents: () => set({ builtinAgents: [] }),
  clearCustomAgents: () => set({ customAgents: [] }),
  clearAll: () => set({ builtinAgents: [], customAgents: [] }),
}));
