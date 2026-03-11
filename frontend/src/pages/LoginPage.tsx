import { useState } from 'react';
import { Bot } from 'lucide-react';
import LoginForm from '@/components/auth/LoginForm';
import RegisterForm from '@/components/auth/RegisterForm';

export default function LoginPage() {
  const [isLogin, setIsLogin] = useState(true);

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100 flex items-center justify-center p-4">
      <div className="w-full max-w-md">
        {/* Logo 和标题 */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-16 h-16 bg-primary-600 rounded-2xl shadow-lg mb-4">
            <Bot size={32} className="text-white" />
          </div>
          <h1 className="text-3xl font-bold text-gray-900 mb-2">
            nanoWebAgent
          </h1>
          <p className="text-gray-600">
            {isLogin ? '登录您的账号' : '创建新账号'}
          </p>
        </div>

        {/* 表单卡片 */}
        <div className="bg-white rounded-2xl shadow-xl p-8">
          {isLogin ? (
            <LoginForm onSwitch={() => setIsLogin(false)} />
          ) : (
            <RegisterForm onSwitch={() => setIsLogin(true)} />
          )}
        </div>

        {/* 底部说明 */}
        <div className="mt-6 text-center text-xs text-gray-500">
          <p>登录即表示您同意我们的</p>
          <div className="flex justify-center gap-2 mt-1">
            <a href="#" className="text-primary-600 hover:underline">
              服务条款
            </a>
            <span>和</span>
            <a href="#" className="text-primary-600 hover:underline">
              隐私政策
            </a>
          </div>
        </div>
      </div>
    </div>
  );
}
