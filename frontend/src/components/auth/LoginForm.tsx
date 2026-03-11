import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Mail, Lock, KeyRound, AlertCircle } from 'lucide-react';
import { authService } from '@/services/authService';

type LoginType = 'password' | 'code';

interface LoginFormProps {
  onSwitch: () => void;
}

export default function LoginForm({ onSwitch }: LoginFormProps) {
  const navigate = useNavigate();
  const [loginType, setLoginType] = useState<LoginType>('password');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [code, setCode] = useState('');
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isSendingCode, setIsSendingCode] = useState(false);
  const [countdown, setCountdown] = useState(0);

  const getTabButtonClass = (type: LoginType) => {
    const baseClass = 'flex-1 py-2 px-4 rounded-md text-sm font-medium transition-all';
    if (loginType === type) {
      return `${baseClass} bg-semantic-primary text-primary shadow-sm cursor-pointer`;
    }
    return `${baseClass} text-gray-700 hover:bg-semantic-tertiary hover:text-primary cursor-pointer`;
  };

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
      await authService.sendVerificationCode('reset_password', { email });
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

  // 处理登录提交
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

    if (loginType === 'password' && !password) {
      setError('请输入密码');
      return;
    }

    if (loginType === 'code' && !code) {
      setError('请输入验证码');
      return;
    }

    setIsLoading(true);

    try {
      if (loginType === 'password') {
        await authService.loginWithPassword({ email, password });
      } else {
        await authService.loginWithCode({ email, code });
      }
      // 登录成功，跳转到聊天页面
      navigate('/');
    } catch (err: any) {
      setError(err.response?.data?.detail || '登录失败，请检查您的凭据');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <form className="space-y-5" onSubmit={handleSubmit}>
      {/* 登录方式切换 */}
      <div className="flex gap-2 p-1 bg-semantic-tertiary rounded-lg">
        <button
          type="button"
          onClick={() => {
            setLoginType('password');
            setError('');
          }}
          className={getTabButtonClass('password')}
        >
          密码登录
        </button>
        <button
          type="button"
          onClick={() => {
            setLoginType('code');
            setError('');
          }}
          className={getTabButtonClass('code')}
        >
          验证码登录
        </button>
      </div>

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

      {/* 密码/验证码输入 */}
      {loginType === 'password' ? (
        <div className="relative">
          <Lock size={18} className="absolute left-3 top-1/2 -translate-y-1/2 text-tertiary" />
          <input
            type="password"
            placeholder="密码"
            className="w-full pl-10 pr-4 py-3 border border-semantic-border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-600 focus:border-transparent transition-all"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
          />
        </div>
      ) : (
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
      )}

      {/* 登录按钮 */}
      <button
        type="submit"
        disabled={isLoading}
        className="w-full py-3 bg-primary-600 hover:bg-primary-700 active:bg-primary-800 text-white rounded-lg font-medium transition-colors shadow-sm hover:shadow cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed"
      >
        {isLoading ? '登录中...' : '登录'}
      </button>

      {/* 切换到注册 */}
      <div className="text-center text-sm text-gray-700">
        没有账号？{' '}
        <button
          type="button"
          onClick={onSwitch}
          className="text-primary-600 hover:text-primary-700 font-medium hover:underline cursor-pointer transition-colors"
        >
          立即注册
        </button>
      </div>
    </form>
  );
}
