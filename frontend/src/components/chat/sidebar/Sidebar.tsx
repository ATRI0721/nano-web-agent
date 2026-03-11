import { useState } from 'react';
import unfoldIcon from '@/assets/unfold.svg';
import logoIcon from "@/assets/logo.svg";
import SidebarContent from '@/components/chat/sidebar/SidebarContent';
import { UserSettingsButton } from '@/components/chat/settings';

const Sidebar = () => {
  const [isCollapsed, setIsCollapsed] = useState(false);

  return (
    <div
      className={`${isCollapsed ? "w-16" : "w-64"} h-screen bg-gray-50 border-r border-gray-200 flex flex-col relative flex-shrink-0`}
    >
      {!isCollapsed && (
          <SidebarContent onCollapse={() => setIsCollapsed(true)} />
      )}

      {/* Collapsed State */}
      {isCollapsed && (
        <div className="flex flex-col items-center gap-4 p-3 h-full">
          <button
            onClick={() => setIsCollapsed(false)}
            className="w-8 h-8 flex items-center justify-center hover:bg-gray-200 rounded-lg transition-colors cursor-pointer"
          >
            <img src={logoIcon} alt="Agent" className="w-6 h-6" />
          </button>
          <button
            onClick={() => setIsCollapsed(false)}
            className="w-8 h-8 flex items-center justify-center hover:bg-gray-200 rounded-lg transition-colors cursor-pointer"
          >
            <img src={unfoldIcon} alt="Unfold" className="w-6 h-6" />
          </button>
          <div className="mt-auto">
            <UserSettingsButton mode="compact" />
          </div>
        </div>
      )}
    </div>
  );
};

export default Sidebar;
