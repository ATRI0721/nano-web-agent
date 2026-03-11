import { create } from 'zustand';
import type { User, AuthResponse } from '@/types/auth';

interface AuthState {
  // 状态
  user: User | null;
  isAuthenticated: boolean;

  // 数据操作 - 纯同步操作
  setUser: (user: User | null) => void;
  setAuth: (authResponse: AuthResponse) => void;
  clearAuth: () => void;

  // 辅助方法
  updateUser: (updates: Partial<User>) => void;
}

export const useAuthStore = create<AuthState>((set) => ({
  // 初始状态
  user: null,
  isAuthenticated: false,
  isLoading: false,

  // 数据操作
  setUser: (user) => set({ user, isAuthenticated: !!user }),

  setAuth: (authResponse) => {
    const { user, access_token } = authResponse;
    // 保存 token 到 localStorage
    localStorage.setItem('access_token', access_token);
    localStorage.setItem('user', JSON.stringify(user));
    set({ user, isAuthenticated: true });
  },

  clearAuth: () => {
    // 清除 localStorage
    localStorage.removeItem('access_token');
    localStorage.removeItem('user');
    set({ user: null, isAuthenticated: false });
  },

  // 辅助方法
  updateUser: (updates) =>
    set((state) => ({
      user: state.user ? { ...state.user, ...updates } : null,
    })),
}));
