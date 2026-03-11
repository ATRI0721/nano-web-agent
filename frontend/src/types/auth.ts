// Auth 相关类型定义
export interface User {
  id: string;
  email: string;
  created_at: string;
  is_active: boolean;
}

export interface AuthResponse {
  user: User;
  access_token: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface LoginWithCodeRequest {
  email: string;
  code: string;
}

export interface RegisterRequest {
  email: string;
  verification_code: string;
  password: string;
}

export interface SendVerificationRequest {
  email: string;
}

export interface VerifyEmailRequest {
  email: string;
  code: string;
}

export interface VerifyEmailResponse {
  message: string;
  valid: boolean;
}
