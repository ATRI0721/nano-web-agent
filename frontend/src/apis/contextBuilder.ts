import api from './api';
import type {
  ContextBuilder,
  CreateContextBuilderRequest,
  UpdateContextBuilderRequest,
} from '@/types/context';

/**
 * Context Builder 模块 API
 */

// 获取内置 Context Builder 列表
export const getBuiltinContextBuilders = async (): Promise<
  ContextBuilder[]
> => {
  const response = await api.get<ContextBuilder[]>(
    '/context-builder/list'
  );
  return response.data;
};

// 获取内置 Context Builder 详情
export const getBuiltinContextBuilder = async (
  builderName: string
): Promise<ContextBuilder> => {
  const response = await api.get<ContextBuilder>(
    `/context-builder/builtin/${builderName}`
  );
  return response.data;
};

// 获取自定义 Context Builder 列表
export const getCustomContextBuilders = async (): Promise<
  ContextBuilder[]
> => {
  const response = await api.get<ContextBuilder[]>('/context-builder/my');
  return response.data;
};

// 获取自定义 Context Builder 详情
export const getCustomContextBuilder = async (
  builderName: string
): Promise<ContextBuilder> => {
  const response = await api.get<ContextBuilder>(
    `/context-builder/my/${builderName}`
  );
  return response.data;
};

// 创建自定义 Context Builder
export const createContextBuilder = async (
  data: CreateContextBuilderRequest
): Promise<ContextBuilder> => {
  const response = await api.post<ContextBuilder>(
    '/context-builder/my',
    data
  );
  return response.data;
};

// 更新自定义 Context Builder
export const updateContextBuilder = async (
  builderName: string,
  data: UpdateContextBuilderRequest
): Promise<ContextBuilder> => {
  const response = await api.put<ContextBuilder>(
    `/context-builder/my/${builderName}`,
    data
  );
  return response.data;
};

// 删除自定义 Context Builder
export const deleteContextBuilder = async (
  builderName: string
): Promise<{ detail: string }> => {
  const response = await api.delete<{ detail: string }>(
    `/context-builder/my/${builderName}`
  );
  return response.data;
};
