import { useRef } from 'react';
import type { Message } from '@/types';
import UserMessage from './UserMessage';
import AIMessage from './AIMessage';
import ArrowDownIcon from '@/assets/arrow-down.svg';

interface MessageListProps {
  messages: Message[];
}

// 将消息列表按用户/AI分组
const groupMessages = (messages: Message[]): Array<{ type: 'user' | 'ai'; messages: Message[] }> => {
  const groups: Array<{ type: 'user' | 'ai'; messages: Message[] }> = [];
  let currentGroup: { type: 'user' | 'ai'; messages: Message[] } | null = null;

  for (const message of messages) {
    const type = message.role === 'user' ? 'user' : 'ai';

    if (!currentGroup) {
      currentGroup = { type, messages: [message] };
    } else if (currentGroup.type === type) {
      currentGroup.messages.push(message);
    } else {
      groups.push(currentGroup);
      currentGroup = { type, messages: [message] };
    }
  }

  if (currentGroup) {
    groups.push(currentGroup);
  }

  return groups;
};

const MessageList = ({ messages }: MessageListProps) => {
  const scrollContainerRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    if (scrollContainerRef.current) {
      scrollContainerRef.current.scrollTop = scrollContainerRef.current.scrollHeight;
    }
  };

  const groupedMessages = groupMessages(messages);

  return (
    <div className="relative flex-1 overflow-hidden">
      <div
        ref={scrollContainerRef}
        className="absolute inset-0 overflow-y-auto overflow-x-hidden px-4 py-6"
      >
        <div className="max-w-4xl mx-auto space-y-8">
          {groupedMessages.map((group, index) => (
            <div key={`${group.type}-group-${index}`} className="my-2">
              {group.type === "user" ? (
                group.messages.map((message) => (
                  <UserMessage key={message.id} message={message} />
                ))
              ) : (
                <AIMessage messages={group.messages} />
              )}
            </div>
          ))}
        </div>
      </div>

      {/* 渐变朦胧蒙版特效 */}
      <div className="absolute bottom-0 left-0 right-0 h-8 pointer-events-none">
        <div
          className="w-full h-full bg-gradient-to-t from-white via-white/60 to-transparent"
          aria-hidden="true"
        />
      </div>

      {/* 滚动到底部按钮 - 对齐到聊天列表内容区域右下角 */}
      <div className="absolute inset-0 pointer-events-none flex justify-center">
        <div className="relative w-full max-w-4xl h-full">
          <button
            onClick={scrollToBottom}
            className="cursor-pointer absolute bottom-6 right-4 w-10 h-10 bg-white border border-gray-200 rounded-full shadow-lg flex items-center justify-center hover:bg-gray-50 hover:shadow-xl transition-all duration-200 active:scale-95 z-10 pointer-events-auto"
            aria-label="滚动到底部"
          >
            <img src={ArrowDownIcon} alt="向下" className="w-5 h-5" />
          </button>
        </div>
      </div>
    </div>
  );
};

export default MessageList;
