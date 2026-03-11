import type { Message } from '@/types';

interface UserMessageProps {
  message: Message;
}

const UserMessage = ({ message }: UserMessageProps) => {
  return (
    <div className="flex justify-end">
      <div className="rounded-2xl px-4 py-3 max-w-[80%] bg-primary-100 text-primary-900">
        <div className="text-sm leading-relaxed whitespace-pre-wrap break-words">
          {message.content || <span className="text-gray-400 italic">（无内容）</span>}
        </div>
      </div>
    </div>
  );
};

export default UserMessage;
