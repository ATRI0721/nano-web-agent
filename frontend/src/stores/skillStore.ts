import { create } from 'zustand';
import type { Skill } from '@/types/skill';

interface SkillState {
  // 状态
  skills: Skill[];

  // 数据操作 - 纯同步操作
  setSkills: (skills: Skill[]) => void;

  // 查询方法
  getSkillByName: (skillName: string) => Skill | undefined;
  getSkillsByCategory: (category: string) => Skill[];

  // 清空数据
  clear: () => void;
}

export const useSkillStore = create<SkillState>((set, get) => ({
  // 初始状态
  skills: [],

  // 数据操作
  setSkills: (skills) => set({ skills }),

  // 查询方法
  getSkillByName: (skillName) => {
    const { skills } = get();
    return skills.find((skill) => skill.name === skillName);
  },

  getSkillsByCategory: (category) => {
    const { skills } = get();
    return skills.filter((skill) => skill.metadata?.category === category);
  },

  // 清空数据
  clear: () => set({ skills: [] }),
}));
