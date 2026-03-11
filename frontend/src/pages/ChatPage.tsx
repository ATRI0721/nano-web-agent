import { useEffect, useState } from 'react';
import ChatHeader from '@/components/chat/ChatHeader';
import ChatArea from '@/components/chat/ChatArea';
import { Sidebar } from '@/components/chat/sidebar';
import { GlobalDialog } from '@/components/ui/GlobalDialog';
import { GlobalTip } from '@/components/ui/GlobalTip';
import { Toaster } from '@/components/ui/sonner';
import { useAuthStore } from '@/stores/authStore';
import { conversationService } from '@/services/conversationService';
import { agentService } from '@/services/agentService';
import { contextBuilderService } from '@/services/contextBuilderService';
import { contextProviderService } from '@/services/contextProviderService';
import { skillService } from '@/services/skillService';
import { toolService } from '@/services/toolService';
import { fileService } from '@/services';

const ChatPage = () => {
  const { user } = useAuthStore();
  const [isInitialized, setIsInitialized] = useState(false);

  // 页面初始化 - 加载所有必要的数据
  useEffect(() => {
    const initializePage = async () => {
      if (!user?.id || isInitialized) return;

      try {
        // 并行加载所有初始数据
        await Promise.all([
          // 初始化各个服务
          conversationService.initialize().catch(() => {}),
          agentService.initialize().catch(() => {}),
          contextBuilderService.initialize().catch(() => {}),
          contextProviderService.initialize().catch(() => {}),
          skillService.initialize().catch(() => {}),
          toolService.initialize().catch(() => {}),
          fileService.initialize().catch(() => {}),
        ]);

        setIsInitialized(true);
      } catch (error) {
        console.error('Failed to initialize page:', error);
      }
    };

    initializePage();
  }, [user?.id, isInitialized]);

  return (
    <>
      <div className="flex w-full h-screen bg-white font-sans text-sm overflow-hidden">
        {/* Sidebar */}
        <Sidebar />

        {/* Main Content Container */}
        <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
          {/* Header - full width */}
          <ChatHeader />

          {/* Content area with centered chat */}
          <div className="flex-1 flex items-start justify-center overflow-x-hidden">
            {/* Chat Area - 50% width, centered */}
            <ChatArea />
          </div>
        </div>
      </div>
      <GlobalDialog />
      <GlobalTip />
      <Toaster />
    </>
  );
};

export default ChatPage;
