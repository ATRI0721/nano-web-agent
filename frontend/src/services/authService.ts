import {
  sendVerificationCode,
  verifyEmailCode,
  verifyAuth,
  refreshToken,
} from '@/apis/auth';
import {
  register,
  loginWithCode,
  loginWithPassword,
  deleteUser,
} from '@/apis/user';
import type {
  AuthResponse,
  RegisterRequest,
  LoginRequest,
  LoginWithCodeRequest,
  SendVerificationRequest,
  VerifyEmailRequest,
  VerifyEmailResponse,
} from '@/types/auth';
import { useAuthStore } from '@/stores/authStore';

/**
 * 认证服务
 * 封装认证相关的 API 调用和业务逻辑
 */
export const authService = {
  /**
   * 用户注册
   */
  async register(data: RegisterRequest): Promise<AuthResponse> {
    const response = await register(data);

    // 保存认证信息到 store
    useAuthStore.getState().setAuth(response);

    return response;
  },

  /**
   * 验证码登录
   */
  async loginWithCode(data: LoginWithCodeRequest): Promise<AuthResponse> {
    const response = await loginWithCode(data);

    // 保存认证信息到 store
    useAuthStore.getState().setAuth(response);

    return response;
  },

  /**
   * 密码登录
   */
  async loginWithPassword(data: LoginRequest): Promise<AuthResponse> {
    const response = await loginWithPassword(data);

    // 保存认证信息到 store
    useAuthStore.getState().setAuth(response);

    return response;
  },

  /**
   * 发送验证码
   * @param type - 验证码类型：register(注册) | reset_password(重置密码)
   * @param data - 邮箱信息
   */
  async sendVerificationCode(
    type: 'register' | 'reset_password',
    data: SendVerificationRequest
  ): Promise<{ message: string }> {
    return await sendVerificationCode(type, data);
  },

  /**
   * 验证邮箱验证码
   */
  async verifyEmailCode(data: VerifyEmailRequest): Promise<VerifyEmailResponse> {
    return await verifyEmailCode(data);
  },

  /**
   * 验证用户身份（检查当前登录状态）
   */
  async verifyAuth(): Promise<AuthResponse> {
    const response = await verifyAuth();

    // 更新 store 中的用户信息
    useAuthStore.getState().setAuth(response);

    return response;
  },

  /**
   * 刷新 Token
   */
  async refreshToken(): Promise<AuthResponse> {
    const response = await refreshToken();

    // 更新 store 中的认证信息
    useAuthStore.getState().setAuth(response);

    return response;
  },

  /**
   * 删除用户账号
   */
  async deleteUser(): Promise<{ message: string }> {
    const response = await deleteUser();

    // 清除认证信息
    this.logout();

    return response;
  },

  /**
   * 登出
   */
  logout(): void {
    // 清除 store 中的认证信息
    useAuthStore.getState().clearAuth();
  },

  /**
   * 获取当前用户信息
   */
  getCurrentUser() {
    return useAuthStore.getState().user;
  },

  /**
   * 检查是否已登录
   */
  isAuthenticated(): boolean {
    return useAuthStore.getState().isAuthenticated;
  },

  /**
   * 更新用户信息
   */
  updateUser(updates: {
    email?: string;
    is_active?: boolean;
  }): void {
    useAuthStore.getState().updateUser(updates);
  },

  /**
   * 初始化认证状态（从 localStorage 恢复）
   * 应该在应用启动时调用此方法
   */
  async initialize(): Promise<void> {
    // 从 localStorage 恢复基本状态
    const token = localStorage.getItem('access_token');
    const userStr = localStorage.getItem('user');

    if (token && userStr) {
      try {
        const user = JSON.parse(userStr);
        useAuthStore.getState().setUser(user);

        // 验证 token 有效性
        try {
          await this.verifyAuth();
        } catch (error) {
          // 如果验证失败，清除认证信息
          console.error('Token verification failed:', error);
          this.logout();
        }
      } catch (error) {
        console.error('Failed to parse user from localStorage:', error);
        this.logout();
      }
    }
  },
};
