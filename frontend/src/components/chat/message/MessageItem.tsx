import type { Message } from '@/types';
import UserMessage from './UserMessage';
import AIMessage from './AIMessage';

interface MessageItemProps {
  message: Message;
}

const MessageItem = ({ message }: MessageItemProps) => {
  if (message.role === 'user') {
    return <UserMessage message={message} />;
  }

  // AI消息和系统消息
  return <AIMessage messages={[message]} />;
};

export default MessageItem;
