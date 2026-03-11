// Agent 相关类型定义
export interface Agent {
  name: string;
  description: string;
  system_prompt: string;
  tool_names: string[];
  skill_names: string[];
  type: 'builtin' | 'custom';
}

export interface CreateAgentRequest {
  name: string;
  description: string;
  system_prompt: string;
  tool_names?: string[];
  skill_names?: string[];
}

export interface UpdateAgentRequest {
  description?: string;
  system_prompt?: string;
  tool_names?: string[];
  skill_names?: string[];
}
