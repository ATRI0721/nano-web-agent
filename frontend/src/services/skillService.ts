import {
  getSkills,
  getSkill,
} from '@/apis/skill';
import type { Skill } from '@/types/skill';
import { useSkillStore } from '@/stores/skillStore';

/**
 * Skill 服务
 * 封装 Skill 相关的 API 调用和业务逻辑
 */
export const skillService = {
  /**
   * 获取 Skill 列表
   */
  async fetchSkills(): Promise<Skill[]> {
    const skills = await getSkills();
    useSkillStore.getState().setSkills(skills);
    return skills;
  },

  /**
   * 获取 Skill 详情
   */
  async fetchSkill(skillName: string): Promise<Skill> {
    const skill = await getSkill(skillName);
    return skill;
  },

  /**
   * 根据名称查找 Skill
   */
  findSkillByName(skillName: string): Skill | undefined {
    return useSkillStore.getState().getSkillByName(skillName);
  },

  /**
   * 根据分类查找 Skills
   */
  findSkillsByCategory(category: string): Skill[] {
    return useSkillStore.getState().getSkillsByCategory(category);
  },

  /**
   * 获取所有 Skills
   */
  getAllSkills(): Skill[] {
    return useSkillStore.getState().skills;
  },

  /**
   * 清空所有 Skill 数据
   */
  clearAll(): void {
    useSkillStore.getState().clear();
  },

  /**
   * 初始化：加载所有 Skill 数据
   */
  async initialize(): Promise<void> {
    await this.fetchSkills();
  },
};
