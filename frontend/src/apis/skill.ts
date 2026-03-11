import api from './api';
import type { Skill } from '@/types/skill';

/**
 * Skill 模块 API
 */

// 获取 Skill 列表
export const getSkills = async (): Promise<Skill[]> => {
  const response = await api.get<Skill[]>('/skill/list');
  return response.data;
};

// 获取 Skill 详情
export const getSkill = async (skillName: string): Promise<Skill> => {
  const response = await api.get<Skill>(`/skill/${skillName}`);
  return response.data;
};
