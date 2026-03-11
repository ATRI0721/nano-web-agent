import api from './api';
import type {
  RegisterRequest,
  LoginRequest,
  LoginWithCodeRequest,
} from '@/types/auth';

/**
 * 用户模块 API
 */

// 用户注册
export const register = async (
  data: RegisterRequest
): Promise<{
  user: {
    id: string;
    email: string;
    created_at: string;
    is_active: boolean;
  };
  access_token: string;
}> => {
  const response = await api.post<{
    user: {
      id: string;
      email: string;
      created_at: string;
      is_active: boolean;
    };
    access_token: string;
  }>('/user/register', data);
  return response.data;
};

// 验证码登录
export const loginWithCode = async (
  data: LoginWithCodeRequest
): Promise<{
  user: {
    id: string;
    email: string;
    created_at: string;
    is_active: boolean;
  };
  access_token: string;
}> => {
  const response = await api.post<{
    user: {
      id: string;
      email: string;
      created_at: string;
      is_active: boolean;
    };
    access_token: string;
  }>('/user/login/code', data);
  return response.data;
};

// 密码登录
export const loginWithPassword = async (
  data: LoginRequest
): Promise<{
  user: {
    id: string;
    email: string;
    created_at: string;
    is_active: boolean;
  };
  access_token: string;
}> => {
  const response = await api.post<{
    user: {
      id: string;
      email: string;
      created_at: string;
      is_active: boolean;
    };
    access_token: string;
  }>('/user/login/password', data);
  return response.data;
};

// 删除用户
export const deleteUser = async (): Promise<{ message: string }> => {
  const response = await api.delete<{ message: string }>('/user/delete');
  return response.data;
};
