import { useState } from 'react';
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
} from '@/components/ui/dialog';
import { useAuthStore } from '@/stores/authStore';
import { useUIStore } from '@/stores/uiStore';
import { conversationService } from '@/services/conversationService';

interface SettingsItemProps {
  text: string;
  bt?: boolean;
  children: React.ReactNode;
}

function SettingsItem({ text, bt = true, children }: SettingsItemProps) {
  return (
    <div
      className="flex items-center justify-between w-full h-14"
      style={bt ? { borderTop: '1px solid #eee' } : {}}
    >
      <div className="leading-8">{text}</div>
      {children}
    </div>
  );
}

const GeneralSetting = () => {
  const { theme, setTheme } = useUIStore();

  const handleThemeChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    const newTheme = e.target.value as 'system' | 'light' | 'dark';
    setTheme(newTheme);
  };

  return (
    <SettingsItem text="主题" bt={false}>
      <select
        className="select select-primary w-fit cursor-pointer rounded-md border border-gray-300 bg-white px-3 py-1.5 text-sm"
        onChange={handleThemeChange}
        value={theme}
      >
        <option value="system">跟随系统</option>
        <option value="light">浅色</option>
        <option value="dark">深色</option>
      </select>
    </SettingsItem>
  );
};

const AccountSetting = () => {
  const { user, clearAuth } = useAuthStore();
  const [isDeleting, setIsDeleting] = useState(false);

  const handleDeleteAllConversations = async () => {
    if (confirm('确定要删除所有对话吗？此操作不可恢复。')) {
      try {
        setIsDeleting(true);
        await conversationService.clearAll();
        alert('所有对话已删除');
      } catch (error) {
        console.error('Failed to delete all conversations:', error);
        alert('删除失败，请重试');
      } finally {
        setIsDeleting(false);
      }
    }
  };

  const handleLogout = () => {
    clearAuth();
    window.location.href = '/login';
  };

  return (
    <div className="flex flex-col items-center w-full my-2">
      <SettingsItem text="邮箱" bt={false}>
        <div className="text-gray-500">{user?.email || 'user@example.com'}</div>
      </SettingsItem>
      <SettingsItem text="删除所有对话">
        <div
          className={`bg-red-500 rounded-lg px-2 py-1 cursor-pointer text-white text-sm hover:bg-red-600 transition-colors ${isDeleting ? 'opacity-50 cursor-not-allowed' : ''}`}
          onClick={handleDeleteAllConversations}
        >
          {isDeleting ? '删除中...' : '删除'}
        </div>
      </SettingsItem>
      <SettingsItem text="退出登录">
        <div
          className="bg-gray-500 rounded-lg px-2 py-1 cursor-pointer text-white text-sm hover:bg-gray-600 transition-colors"
          onClick={handleLogout}
        >
          退出
        </div>
      </SettingsItem>
    </div>
  );
};

interface SettingsDialogProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
}

export default function SettingsDialog({ open, onOpenChange }: SettingsDialogProps) {
  const [form, setForm] = useState(0);

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-[32rem]">
        <DialogHeader>
          <DialogTitle>系统设置</DialogTitle>
          <DialogDescription>
            管理您的应用程序设置和账户偏好
          </DialogDescription>
        </DialogHeader>

        <div className="w-full grid grid-cols-2 bg-gray-100 rounded-xl p-[0.25rem] h-10 my-4">
          <div
            className={`rounded-lg p-0.5 text-center cursor-pointer transition-all ${
              form === 0 ? 'bg-white font-bold shadow-sm' : ''
            }`}
            onClick={() => setForm(0)}
          >
            通用设置
          </div>
          <div
            className={`rounded-lg p-0.5 text-center cursor-pointer transition-all ${
              form === 1 ? 'bg-white font-bold shadow-sm' : ''
            }`}
            onClick={() => setForm(1)}
          >
            账户管理
          </div>
        </div>

        {form === 0 && <GeneralSetting />}
        {form === 1 && <AccountSetting />}
      </DialogContent>
    </Dialog>
  );
}
