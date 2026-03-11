// Tool 相关类型定义
export interface ToolParameter {
  type: string;
  description?: string;
  properties?: Record<string, ToolParameterProperty>;
  required?: string[];
  default?: any;
}

export interface ToolParameterProperty {
  type: string;
  description?: string;
  default?: any;
}

export interface Tool {
  name: string;
  description: string;
  parameters: ToolParameter;
}
