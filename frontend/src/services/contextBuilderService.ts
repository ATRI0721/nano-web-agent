import {
  getBuiltinContextBuilders,
  getCustomContextBuilders,
  createContextBuilder,
  updateContextBuilder,
  deleteContextBuilder,
} from '@/apis/contextBuilder';
import type {
  ContextBuilder,
  CreateContextBuilderRequest,
  UpdateContextBuilderRequest,
} from '@/types/context';
import { useContextBuilderStore } from '@/stores/contextBuilderStore';

/**
 * Context Builder 服务
 * 封装 Context Builder 相关的 API 调用和业务逻辑
 */
export const contextBuilderService = {
  /**
   * 获取内置 Context Builder 列表
   */
  async fetchBuiltinContextBuilders(): Promise<ContextBuilder[]> {
    const builders = await getBuiltinContextBuilders();
    // 确保每个 builder 都有 type 字段
    const buildersWithType = builders.map(builder => ({
      ...builder,
      type: 'builtin' as const
    }));
    useContextBuilderStore.getState().setBuiltinContextBuilders(buildersWithType);
    return buildersWithType;
  },

  /**
   * 获取自定义 Context Builder 列表
   */
  async fetchCustomContextBuilders(): Promise<ContextBuilder[]> {
    const builders = await getCustomContextBuilders();
    // 确保每个 builder 都有 type 字段
    const buildersWithType = builders.map(builder => ({
      ...builder,
      type: 'custom' as const
    }));
    useContextBuilderStore.getState().setCustomContextBuilders(buildersWithType);
    return buildersWithType;
  },

  /**
   * 获取所有 Context Builder（内置 + 自定义）
   */
  async fetchAllContextBuilders(): Promise<{
    builtinBuilders: ContextBuilder[];
    customBuilders: ContextBuilder[];
  }> {
    const [builtinBuilders, customBuilders] = await Promise.all([
      this.fetchBuiltinContextBuilders(),
      this.fetchCustomContextBuilders(),
    ]);

    return { builtinBuilders, customBuilders };
  },

  /**
   * 创建自定义 Context Builder
   */
  async createContextBuilder(
    data: CreateContextBuilderRequest
  ): Promise<ContextBuilder> {
    const builder = await createContextBuilder(data);

    // 确保 type 字段正确
    const builderWithType = {
      ...builder,
      type: 'custom' as const
    };

    // 添加到 store
    useContextBuilderStore.getState().addCustomContextBuilder(builderWithType);

    return builderWithType;
  },

  /**
   * 更新自定义 Context Builder
   */
  async updateContextBuilder(
    builderName: string,
    data: UpdateContextBuilderRequest
  ): Promise<ContextBuilder> {
    const builder = await updateContextBuilder(builderName, data);

    // 确保 type 字段正确
    const builderWithType = {
      ...builder,
      type: 'custom' as const
    };

    // 更新 store 中的 builder
    useContextBuilderStore.getState().updateCustomContextBuilder(builderName, builderWithType);

    return builderWithType;
  },

  /**
   * 删除自定义 Context Builder
   */
  async deleteContextBuilder(builderName: string): Promise<void> {
    await deleteContextBuilder(builderName);

    // 从 store 中移除
    useContextBuilderStore.getState().removeCustomContextBuilder(builderName);
  },

  /**
   * 根据名称查找 Context Builder（内置或自定义）
   */
  findContextBuilderByName(builderName: string): ContextBuilder | undefined {
    return useContextBuilderStore.getState().getContextBuilderByName(builderName);
  },

  /**
   * 根据名称查找内置 Context Builder
   */
  findBuiltinContextBuilderByName(builderName: string): ContextBuilder | undefined {
    return useContextBuilderStore.getState().getBuiltinContextBuilderByName(builderName);
  },

  /**
   * 根据名称查找自定义 Context Builder
   */
  findCustomContextBuilderByName(builderName: string): ContextBuilder | undefined {
    return useContextBuilderStore.getState().getCustomContextBuilderByName(builderName);
  },

  /**
   * 获取所有 Context Builder
   */
  getAllContextBuilders(): ContextBuilder[] {
    return useContextBuilderStore.getState().getAllContextBuilders();
  },

  /**
   * 清空内置 Context Builder 数据
   */
  clearBuiltinContextBuilders(): void {
    useContextBuilderStore.getState().clearBuiltinContextBuilders();
  },

  /**
   * 清空自定义 Context Builder 数据
   */
  clearCustomContextBuilders(): void {
    useContextBuilderStore.getState().clearCustomContextBuilders();
  },

  /**
   * 清空所有 Context Builder 数据
   */
  clearAll(): void {
    useContextBuilderStore.getState().clearAll();
  },

  /**
   * 初始化：加载所有 Context Builder 数据
   */
  async initialize(): Promise<void> {
    await this.fetchAllContextBuilders();
  },
};
