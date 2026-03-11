import api from './api';
import type {
  SendVerificationRequest,
  VerifyEmailRequest,
  VerifyEmailResponse,
} from '@/types/auth';

/**
 * 认证模块 API
 */

// 发送验证码
export const sendVerificationCode = async (
  type: 'register' | 'reset_password',
  data: SendVerificationRequest
): Promise<{ message: string }> => {
  const response = await api.post<{ message: string }>(
    `/auth/send-verification/${type}`,
    data
  );
  return response.data;
};

// 验证邮箱验证码
export const verifyEmailCode = async (
  data: VerifyEmailRequest
): Promise<VerifyEmailResponse> => {
  const response = await api.post<VerifyEmailResponse>(
    '/auth/verify-verification',
    data
  );
  return response.data;
};

// 验证用户身份
export const verifyAuth = async (): Promise<{
  user: {
    id: string;
    email: string;
    created_at: string;
    is_active: boolean;
  };
  access_token: string;
}> => {
  const response = await api.get<{
    user: {
      id: string;
      email: string;
      created_at: string;
      is_active: boolean;
    };
    access_token: string;
  }>('/auth/verify');
  return response.data;
};

// 刷新 Token
export const refreshToken = async (): Promise<{
  user: {
    id: string;
    email: string;
    created_at: string;
    is_active: boolean;
  };
  access_token: string;
}> => {
  const response = await api.get<{
    user: {
      id: string;
      email: string;
      created_at: string;
      is_active: boolean;
    };
    access_token: string;
  }>('/auth/refresh-token');
  return response.data;
};
