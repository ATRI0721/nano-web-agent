import { useEffect } from 'react';
import { Database, Wrench } from 'lucide-react';
import { useConversationStore } from '@/stores/conversationStore';
import { useAgentStore } from '@/stores/agentStore';
import { useUIStore } from '@/stores/uiStore';
import { agentService } from '@/services/agentService';
import { contextBuilderService } from '@/services/contextBuilderService';
import { FileBrowserContent } from '@/components/chat/file/FileBrowserContent';
import { VectorDbBrowserContent } from '@/components/chat/vector_db';
import { ToolListContent } from '@/components/chat/tool';
import directoryIcon from '@/assets/directory.svg';
import AgentSelector from './agent/AgentSelector';
import ContextBuilderSelector from './context/ContextBuilderSelector';

const ChatHeader = () => {
  const { currentConversationId, conversationDetails } = useConversationStore();
  const { getAgentByName } = useAgentStore();
  const { pushDialog } = useUIStore();

  // 处理文件管理按钮点击
  const handleFileManagerClick = () => {
    pushDialog({
      title: '文件管理',
      context: <FileBrowserContent />,
    });
  };

  // 处理向量数据库管理按钮点击
  const handleVectorDbClick = () => {
    pushDialog({
      title: '向量数据库管理',
      context: <VectorDbBrowserContent />,
    });
  };

  // 处理工具管理按钮点击
  const handleToolManagerClick = () => {
    pushDialog({
      title: '工具列表',
      context: <ToolListContent />,
    });
  };

  // 初始化：加载代理和上下文构建器列表
  useEffect(() => {
    const initializeData = async () => {
      try {
        await Promise.all([
          agentService.fetchBuiltinAgents().catch(() => {}),
          agentService.fetchCustomAgents().catch(() => {}),
          contextBuilderService.fetchBuiltinContextBuilders().catch(() => {}),
          contextBuilderService.fetchCustomContextBuilders().catch(() => {}),
        ]);
      } catch (error) {
        console.error('Failed to initialize header data:', error);
      }
    };

    initializeData();
  }, []);

  // 获取当前会话的标题
  const getCurrentTitle = () => {
    if (currentConversationId) {
      const detail = conversationDetails[currentConversationId];
      if (detail) {
        const agent = getAgentByName(detail.agent_name);
        return agent?.name || 'Chat';
      }
    }
    return 'Chat';
  };

  return (
    <div className="h-14 flex items-center justify-center px-4 bg-white flex-shrink-0 relative">
      {/* 左侧按钮 - 绝对定位 */}
      <div className="absolute left-4 flex items-center gap-2">
        <AgentSelector />
        <ContextBuilderSelector />
      </div>

      {/* 标题 - 居中 */}
      <h1 className="font-semibold text-gray-900 text-base">
        {getCurrentTitle()}
      </h1>

      {/* 右侧按钮 - 绝对定位 */}
      <div className="absolute right-4 flex items-center gap-2">
        <button
          onClick={handleToolManagerClick}
          className="p-2 hover:bg-gray-100 rounded-lg transition-colors cursor-pointer"
          title="工具列表"
        >
          <Wrench className="w-5 h-5 text-gray-700" />
        </button>
        <button
          onClick={handleVectorDbClick}
          className="p-2 hover:bg-gray-100 rounded-lg transition-colors cursor-pointer"
          title="向量数据库管理"
        >
          <Database className="w-5 h-5 text-gray-700" />
        </button>
        <button
          onClick={handleFileManagerClick}
          className="p-2 hover:bg-gray-100 rounded-lg transition-colors cursor-pointer"
          title="文件管理"
        >
          <img src={directoryIcon} alt="文件管理" className="w-5 h-5" />
        </button>
      </div>
    </div>
  );
};

export default ChatHeader;
