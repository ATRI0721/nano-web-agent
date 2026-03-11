import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Mail, Lock, KeyRound, AlertCircle } from 'lucide-react';
import { authService } from '@/services/authService';

interface RegisterFormProps {
  onSwitch: () => void;
}

export default function RegisterForm({ onSwitch }: RegisterFormProps) {
  const navigate = useNavigate();
  const [email, setEmail] = useState('');
  const [code, setCode] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isSendingCode, setIsSendingCode] = useState(false);
  const [countdown, setCountdown] = useState(0);

  // 发送验证码
  const handleSendCode = async () => {
    if (!email) {
      setError('请输入邮箱地址');
      return;
    }

    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(email)) {
      setError('请输入有效的邮箱地址');
      return;
    }

    setIsSendingCode(true);
    setError('');

    try {
      await authService.sendVerificationCode('register', { email });
      // 开始倒计时
      setCountdown(60);
      const timer = setInterval(() => {
        setCountdown((prev) => {
          if (prev <= 1) {
            clearInterval(timer);
            return 0;
          }
          return prev - 1;
        });
      }, 1000);
    } catch (err: any) {
      setError(err.response?.data?.detail || '发送验证码失败，请重试');
    } finally {
      setIsSendingCode(false);
    }
  };

  // 处理注册提交
  const handleSubmit = async (e: React.SyntheticEvent) => {
    e.preventDefault();
    setError('');

    // 表单验证
    if (!email) {
      setError('请输入邮箱地址');
      return;
    }

    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(email)) {
      setError('请输入有效的邮箱地址');
      return;
    }

    if (!code) {
      setError('请输入验证码');
      return;
    }

    if (!password) {
      setError('请输入密码');
      return;
    }

    if (password.length < 6) {
      setError('密码长度至少为6位');
      return;
    }

    if (password !== confirmPassword) {
      setError('两次输入的密码不一致');
      return;
    }

    setIsLoading(true);

    try {
      await authService.register({ email, verification_code: code, password });
      // 注册成功，跳转到聊天页面
      navigate('/');
    } catch (err: any) {
      setError(err.response?.data?.detail || '注册失败，请重试');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <form className="space-y-5" onSubmit={handleSubmit}>
      {/* 错误提示 */}
      {error && (
        <div className="flex items-center gap-2 p-3 bg-red-50 text-red-700 rounded-lg text-sm">
          <AlertCircle size={16} />
          <span>{error}</span>
        </div>
      )}

      {/* 邮箱输入 */}
      <div className="relative">
        <Mail size={18} className="absolute left-3 top-1/2 -translate-y-1/2 text-tertiary" />
        <input
          type="email"
          placeholder="邮箱地址"
          className="w-full pl-10 pr-4 py-3 border border-semantic-border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-600 focus:border-transparent transition-all"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
        />
      </div>

      {/* 验证码输入 */}
      <div className="flex gap-2">
        <div className="relative flex-1">
          <KeyRound size={18} className="absolute left-3 top-1/2 -translate-y-1/2 text-tertiary" />
          <input
            type="text"
            placeholder="验证码"
            className="w-full pl-10 pr-4 py-3 border border-semantic-border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-600 focus:border-transparent transition-all"
            value={code}
            onChange={(e) => setCode(e.target.value)}
          />
        </div>
        <button
          type="button"
          onClick={handleSendCode}
          disabled={isSendingCode || countdown > 0}
          className="px-4 py-3 bg-primary-50 text-primary-700 border border-primary-200 rounded-lg hover:bg-primary-100 hover:border-primary-300 active:bg-primary-200 transition-all font-medium text-sm whitespace-nowrap cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {countdown > 0 ? `${countdown}秒后重试` : isSendingCode ? '发送中...' : '发送验证码'}
        </button>
      </div>

      {/* 密码输入 */}
      <div className="relative">
        <Lock size={18} className="absolute left-3 top-1/2 -translate-y-1/2 text-tertiary" />
        <input
          type="password"
          placeholder="密码（至少6位）"
          className="w-full pl-10 pr-4 py-3 border border-semantic-border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-600 focus:border-transparent transition-all"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />
      </div>

      {/* 确认密码 */}
      <div className="relative">
        <Lock size={18} className="absolute left-3 top-1/2 -translate-y-1/2 text-tertiary" />
        <input
          type="password"
          placeholder="确认密码"
          className="w-full pl-10 pr-4 py-3 border border-semantic-border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-600 focus:border-transparent transition-all"
          value={confirmPassword}
          onChange={(e) => setConfirmPassword(e.target.value)}
        />
      </div>

      {/* 注册按钮 */}
      <button
        type="submit"
        disabled={isLoading}
        className="w-full py-3 bg-primary-600 hover:bg-primary-700 active:bg-primary-800 text-white rounded-lg font-medium transition-colors shadow-sm hover:shadow cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed"
      >
        {isLoading ? '注册中...' : '注册'}
      </button>

      {/* 切换到登录 */}
      <div className="text-center text-sm text-gray-700">
        已有账号？{' '}
        <button
          type="button"
          onClick={onSwitch}
          className="text-primary-600 hover:text-primary-700 font-medium hover:underline cursor-pointer transition-colors"
        >
          立即登录
        </button>
      </div>
    </form>
  );
}
