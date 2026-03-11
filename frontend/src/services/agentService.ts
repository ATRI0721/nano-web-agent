import {
  getBuiltinAgents,
  getBuiltinAgent,
  getCustomAgents,
  getCustomAgent,
  createAgent,
  updateAgent,
  deleteAgent,
} from '@/apis/agent';
import type {
  Agent,
  CreateAgentRequest,
  UpdateAgentRequest,
} from '@/types/agent';
import { useAgentStore } from '@/stores/agentStore';

/**
 * Agent 服务
 * 封装 Agent 相关的 API 调用和业务逻辑
 */
export const agentService = {
  /**
   * 获取内置 Agent 列表
   */
  async fetchBuiltinAgents(): Promise<Agent[]> {
    const agents = await getBuiltinAgents();
    // 确保每个 agent 都有 type 字段
    const agentsWithType = agents.map(agent => ({
      ...agent,
      type: 'builtin' as const
    }));
    useAgentStore.getState().setBuiltinAgents(agentsWithType);
    return agentsWithType;
  },

  /**
   * 获取内置 Agent 详情
   */
  async fetchBuiltinAgent(agentName: string): Promise<Agent> {
    const agent = await getBuiltinAgent(agentName);
    return agent;
  },

  /**
   * 获取自定义 Agent 列表
   */
  async fetchCustomAgents(): Promise<Agent[]> {
    const agents = await getCustomAgents();
    // 确保每个 agent 都有 type 字段
    const agentsWithType = agents.map(agent => ({
      ...agent,
      type: 'custom' as const
    }));
    useAgentStore.getState().setCustomAgents(agentsWithType);
    return agentsWithType;
  },

  /**
   * 获取自定义 Agent 详情
   */
  async fetchCustomAgent(agentName: string): Promise<Agent> {
    const agent = await getCustomAgent(agentName);
    return agent;
  },

  /**
   * 获取所有 Agent（内置 + 自定义）
   */
  async fetchAllAgents(): Promise<{
    builtinAgents: Agent[];
    customAgents: Agent[];
  }> {
    const [builtinAgents, customAgents] = await Promise.all([
      this.fetchBuiltinAgents(),
      this.fetchCustomAgents(),
    ]);

    return { builtinAgents, customAgents };
  },

  /**
   * 创建自定义 Agent
   */
  async createCustomAgent(
    data: CreateAgentRequest
  ): Promise<Agent> {
    const agent = await createAgent(data);

    // 确保 type 字段正确
    const agentWithType = {
      ...agent,
      type: 'custom' as const
    };

    // 添加到 store
    useAgentStore.getState().addCustomAgent(agentWithType);

    return agentWithType;
  },

  /**
   * 更新自定义 Agent
   */
  async updateCustomAgent(
    agentName: string,
    data: UpdateAgentRequest
  ): Promise<Agent> {
    const agent = await updateAgent(agentName, data);

    // 确保 type 字段正确
    const agentWithType = {
      ...agent,
      type: 'custom' as const
    };

    // 更新 store 中的 agent
    useAgentStore.getState().updateCustomAgent(agentName, agentWithType);

    return agentWithType;
  },

  /**
   * 删除自定义 Agent
   */
  async deleteCustomAgent(agentName: string): Promise<void> {
    await deleteAgent(agentName);

    // 从 store 中移除
    useAgentStore.getState().removeCustomAgent(agentName);
  },

  /**
   * 根据名称查找 Agent（内置或自定义）
   */
  findAgentByName(agentName: string): Agent | undefined {
    return useAgentStore.getState().getAgentByName(agentName);
  },

  /**
   * 根据名称查找内置 Agent
   */
  findBuiltinAgentByName(agentName: string): Agent | undefined {
    return useAgentStore.getState().getBuiltinAgentByName(agentName);
  },

  /**
   * 根据名称查找自定义 Agent
   */
  findCustomAgentByName(agentName: string): Agent | undefined {
    return useAgentStore.getState().getCustomAgentByName(agentName);
  },

  /**
   * 获取所有 Agent
   */
  getAllAgents(): Agent[] {
    return useAgentStore.getState().getAllAgents();
  },

  /**
   * 清空内置 Agent 数据
   */
  clearBuiltinAgents(): void {
    useAgentStore.getState().clearBuiltinAgents();
  },

  /**
   * 清空自定义 Agent 数据
   */
  clearCustomAgents(): void {
    useAgentStore.getState().clearCustomAgents();
  },

  /**
   * 清空所有 Agent 数据
   */
  clearAll(): void {
    useAgentStore.getState().clearAll();
  },

  /**
   * 初始化：加载所有 Agent 数据
   */
  async initialize(): Promise<void> {
    await this.fetchAllAgents();
  },
};
