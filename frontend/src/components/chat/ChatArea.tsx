import { useEffect } from 'react';
import { MessageList } from './message';
import ChatInput from './ChatInput';
import { useConversationStore } from '@/stores/conversationStore';
import { conversationService } from '@/services/conversationService';

const ChatArea = () => {
  const { currentConversationId, conversationDetails } = useConversationStore();

  // 当前会话的消息列表
  const currentMessages = currentConversationId
    ? conversationDetails[currentConversationId]?.messages || []
    : [];

  // 当前会话切换时，加载会话详情
  useEffect(() => {
    if (currentConversationId && !conversationDetails[currentConversationId]) {
      conversationService.fetchConversationDetail(currentConversationId)
        .catch(console.error);
    }
  }, [currentConversationId, conversationDetails]);


  return (
    <div className="w-full h-full flex flex-col justify-center min-w-0">
      {currentMessages.length > 0 && <MessageList messages={currentMessages} />}
      <ChatInput />
    </div>
  );
};

export default ChatArea;
