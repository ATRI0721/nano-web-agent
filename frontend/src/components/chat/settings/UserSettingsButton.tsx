import { useState } from 'react';
import { useAuthStore } from '@/stores/authStore';
import SettingsDialog from './SettingsDialog';
import settingIcon from '@/assets/setting.svg';

interface UserSettingsButtonProps {
  mode?: 'compact' | 'full';
}

export default function UserSettingsButton({ mode = 'full' }: UserSettingsButtonProps) {
  const [open, setOpen] = useState(false);
  const { user } = useAuthStore();

  return (
    <>
      {mode === 'compact' ? (
          <button
            onClick={() => setOpen(true)}
            className="p-1.5 text-gray-400 hover:text-gray-600 hover:bg-gray-100 rounded-lg transition-colors"
          >
            <img src={settingIcon} alt="设置" className="w-6 h-6 cursor-pointer" />
          </button>
      ) : (
        <div className="p-4 border-t border-gray-200 bg-white">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-full bg-linear-to-br from-primary-400 to-primary-600 flex items-center justify-center text-white font-medium text-sm">
              {user?.email?.[0]?.toUpperCase() || "U"}
            </div>
            <div className="flex-1 min-w-0">
              <div className="text-xs text-gray-500 truncate">
                {user?.email || "user@example.com"}
              </div>
            </div>
            <button
              onClick={() => setOpen(true)}
              className="p-1.5 text-gray-400 hover:text-gray-600 hover:bg-gray-100 rounded-lg transition-colors"
            >
              <img src={settingIcon} alt="设置" className="w-6 h-6 cursor-pointer" />
            </button>
          </div>
        </div>
      )}

      <SettingsDialog open={open} onOpenChange={setOpen} />
    </>
  );
}
