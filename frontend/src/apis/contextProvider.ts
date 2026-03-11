import api from './api';
import type {
  ContextProvider,
  ContextProviderListResponse,
  ContextProviderParameterMap,
  JSONSchemaParameterDefinition,
} from '@/types/context';

/**
 * 将 JSON Schema 格式的参数定义转换为扁平化格式
 */
function transformParameters(
  parameters: ContextProviderParameterMap | JSONSchemaParameterDefinition
): ContextProviderParameterMap {
  // 如果已经是扁平化格式，直接返回
  if (!parameters || typeof parameters !== 'object') {
    return {};
  }

  // 检查是否是 JSON Schema 格式
  if ('type' in parameters && parameters.type === 'object' && 'properties' in parameters) {
    const schema = parameters as JSONSchemaParameterDefinition;
    return schema.properties || {};
  }

  // 已经是扁平化格式
  return parameters as ContextProviderParameterMap;
}

/**
 * Context Provider 模块 API
 */

// 获取 Context Provider 列表
export const getContextProviders = async (): Promise<
  ContextProviderListResponse[]
> => {
  const response = await api.get<ContextProviderListResponse[]>(
    '/context-provider/list'
  );

  // 转换参数格式
  return response.data.map((provider) => ({
    ...provider,
    parameters: transformParameters(provider.parameters),
  }));
};

// 获取 Context Provider 详情
export const getContextProvider = async (
  providerName: string
): Promise<ContextProvider> => {
  const response = await api.get<ContextProvider>(
    `/context-provider/${providerName}`
  );
  // 转换参数格式
  return {
    ...response.data,
    parameters: transformParameters(response.data.parameters),
  };
};
