import { useEffect, useCallback } from 'react';
import logoIcon from "@/assets/logo.svg";
import collapseIcon from '@/assets/collapse.svg';
import ConversationItem from '@/components/chat/sidebar/ConversationItem';
import { UserSettingsButton } from '@/components/chat/settings';
import { useConversationStore } from '@/stores/conversationStore';
import { useAuthStore } from '@/stores/authStore';
import { conversationService } from '@/services/conversationService';

interface SidebarContentProps {
  onCollapse?: () => void;
}

const SidebarContent = ({ onCollapse }: SidebarContentProps) => {
  const { conversations, currentConversationId, setCurrentConversation } = useConversationStore();
  const { user } = useAuthStore();

  // 初始化：加载会话列表
  useEffect(() => {
    if (user?.id) {
      conversationService.fetchConversations().catch(console.error);
    }
  }, [user?.id]);

  // 新建对话
  const handleNewConversation = () => setCurrentConversation(null);

  // 切换对话
  const handleSelectConversation = useCallback(async (conversationId: string) => {
    try {
      await conversationService.switchConversation(conversationId);
    } catch (error) {
      console.error('Failed to switch conversation:', error);
    }
  }, []);

  // 删除对话
  const handleDeleteConversation = useCallback(async (conversationId: string) => {
    try {
      await conversationService.deleteConversation(conversationId);

    } catch (error) {
      console.error('Failed to delete conversation:', error);
    }
  }, []);

  return (
    <>
      {/* Logo & New Chat */}
      <div className="p-4 border-b border-gray-200">
        <div className="flex items-center justify-between mb-4">
          <button
            onClick={onCollapse}
            className="flex items-center gap-2 hover:opacity-80 transition-opacity cursor-pointer"
          >
            <img src={logoIcon} alt="nanoWebAgent" className="w-6 h-6" />
            <span className="font-semibold text-gray-900">NanoWebAgent</span>
          </button>
          <button
            onClick={onCollapse}
            className="w-8 h-8 flex items-center justify-center hover:bg-gray-200 rounded-lg transition-colors cursor-pointer"
          >
            <img src={collapseIcon} alt="Collapse" className="w-6 h-6" />
          </button>
        </div>

        <button
          onClick={handleNewConversation}
          className="w-full px-4 py-2.5 bg-white border border-gray-200 rounded-lg text-sm font-medium text-gray-700 hover:bg-gray-50 hover:border-gray-300 transition-all flex items-center justify-center gap-2 shadow-sm"
        >
          <svg
            className="w-4 h-4"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M12 4v16m8-8H4"
            />
          </svg>
          新建对话
        </button>
      </div>

      {/* Conversation List */}
      <div className="flex-1 overflow-y-auto px-2">
        <div className="mb-2 px-2 font-light text-gray-500 uppercase tracking-wider">
          最近对话
        </div>
        {conversations.map((conversation) => (
          <ConversationItem
            key={conversation.id}
            id={conversation.id}
            title={conversation.title}
            lastMessage={conversation.title}
            timestamp={new Date(conversation.updated_at).toLocaleDateString()}
            active={conversation.id === currentConversationId}
            onClick={() => handleSelectConversation(conversation.id)}
            onDelete={() => handleDeleteConversation(conversation.id)}
          />
        ))}
      </div>

      {/* User Profile */}
      <UserSettingsButton />
    </>
  );
};

export default SidebarContent;
