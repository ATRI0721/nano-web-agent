// Context Builder 和 Context Provider 相关类型定义

export interface ContextBuilder {
  name: string;
  description: string;
  provider_names: string[];
  provider_configs: ProviderConfigs;
  type: 'builtin' | 'custom';
}

export interface CreateContextBuilderRequest {
  name: string;
  description: string;
  provider_names?: string[];
  provider_configs?: ProviderConfigs;
}

export interface UpdateContextBuilderRequest {
  description?: string;
  provider_names?: string[];
  provider_configs?: ProviderConfigs;
}

// Provider 参数配置定义
export interface ContextProviderParameter {
  type: string;
  description?: string;
  default?: string | number | boolean | unknown[];
}

// Provider 参数配置映射
export interface ContextProviderParameterMap {
  [key: string]: ContextProviderParameter;
}

// Provider 配置值 - 每个 provider 的参数配置
export interface ProviderConfigValue {
  [paramName: string]: string | number | boolean | unknown[] | object;
}

// Provider 配置集合 - 以 provider name 为 key
export interface ProviderConfigs {
  [providerName: string]: ProviderConfigValue;
}

export interface ContextProvider {
  name: string;
  description: string;
  parameters: ContextProviderParameterMap;
}

// JSON Schema 格式的参数定义（后端返回格式）
export interface JSONSchemaProperty {
  type: string;
  description?: string;
  default?: string | number | boolean | unknown[];
  minimum?: number;
  maximum?: number;
  enum?: unknown[];
  properties?: Record<string, JSONSchemaProperty>;
  items?: JSONSchemaProperty;
}

export interface JSONSchemaParameterDefinition {
  type: string;
  properties?: Record<string, JSONSchemaProperty>;
  required?: string[];
}

export interface ContextProviderListResponse {
  name: string;
  description: string;
  parameters: ContextProviderParameterMap | JSONSchemaParameterDefinition;
  required?: string[];
}
