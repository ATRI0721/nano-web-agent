import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

class ApiClient {
  private client;

  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // 请求拦截器：自动添加 token
    this.client.interceptors.request.use(
      (config) => {
        const token = localStorage.getItem('access_token');
        if (token) {
          config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
      },
      (error) => {
        return Promise.reject(error);
      }
    );

    // 响应拦截器：处理错误
    this.client.interceptors.response.use(
      (response) => response,
      (error) => {
        if (error.response?.status === 401) {
          // Token 过期，清除本地存储
          localStorage.removeItem('access_token');
          localStorage.removeItem('user');
          window.location.href = '/login';
        }
        return Promise.reject(error);
      }
    );
  }

  getInstance() {
    return this.client;
  }

  // 设置 token
  setToken(token: string) {
    localStorage.setItem('access_token', token);
  }

  // 清除 token
  clearToken() {
    localStorage.removeItem('access_token');
    localStorage.removeItem('user');
  }

  // 获取 token
  getToken(): string | null {
    return localStorage.getItem('access_token');
  }
}

export const apiClient = new ApiClient();
export default apiClient.getInstance();
