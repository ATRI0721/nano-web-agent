import type { ToolCall } from '@/types';

interface ToolCallCardProps {
  toolCall: ToolCall;
}

const ToolCallCard = ({ toolCall }: ToolCallCardProps) => {
  const getStatusColor = (status: ToolCall['status']) => {
    switch (status) {
      case 'completed':
        return 'text-primary-600';
      case 'failed':
        return 'text-red-600';
      case 'pending':
        return 'text-yellow-600';
      default:
        return 'text-gray-600';
    }
  };

  const getStatusText = (status: ToolCall['status']) => {
    switch (status) {
      case 'completed':
        return '✓ 完成';
      case 'failed':
        return '✗ 失败';
      case 'pending':
        return '⟳ 执行中';
      default:
        return status;
    }
  };

  return (
    <div className="p-3 bg-gray-50 rounded-lg border border-gray-200 hover:shadow-sm transition-shadow h-[200px] flex flex-col">
      <div className="flex items-center justify-between mb-2 flex-shrink-0">
        <span className="font-medium text-sm text-gray-700">🔧 {toolCall.name}</span>
        <span className={`text-xs font-medium ${getStatusColor(toolCall.status)}`}>
          {getStatusText(toolCall.status)}
        </span>
      </div>

      <div className="flex-1 overflow-y-auto space-y-2">
        {toolCall.arguments && (
          <div className="text-xs text-gray-600">
            <span className="font-semibold">参数：</span>
            <code className="bg-gray-100 px-1 rounded text-xs break-all block mt-1">
              {toolCall.arguments}
            </code>
          </div>
        )}
        {toolCall.tool_result && (
          <div className="text-xs text-gray-700">
            <span className="font-semibold">结果：</span>
            <div className="mt-1 bg-white p-2 rounded border border-gray-200 whitespace-pre-wrap break-words">
              {toolCall.tool_result.content}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default ToolCallCard;
