import type { Message } from '@/types';
import ToolCallCard from './ToolCallCard';
import ReactMarkdown from 'react-markdown';

interface AIMessageProps {
  messages: Message[];
}

const AIMessage = ({ messages }: AIMessageProps) => {
  return (
    <div className="flex flex-col gap-3">
      {messages.map((message) => (
        <div key={message.id}>
          {/* 消息内容 */}
          {message.content ? (
            <div className="flex justify-start">
              <div className="rounded-2xl px-4 py-3 max-w-[80%] text-gray-800 bg-white">
                <div className="text-sm leading-relaxed break-words prose prose-sm max-w-none">
                  <ReactMarkdown>{message.content}</ReactMarkdown>
                </div>
              </div>
            </div>
          ) : null}

          {/* 工具调用卡片 - 自动换行布局 */}
          {message.tool_calls && message.tool_calls.length > 0 && (
            <div className="flex flex-wrap gap-3 mt-2">
              {message.tool_calls.map((toolCall) => (
                <div key={toolCall.id} className="w-75">
                  <ToolCallCard toolCall={toolCall} />
                </div>
              ))}
            </div>
          )}
        </div>
      ))}
    </div>
  );
};

export default AIMessage;
