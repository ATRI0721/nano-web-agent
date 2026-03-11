import * as React from 'react';
import { useToolStore } from '@/stores/toolStore';
import { useConversationStore } from '@/stores/conversationStore';
import { useAgentStore } from '@/stores/agentStore';
import { Input } from '@/components/ui/input';
import { Search } from 'lucide-react';
import { cn } from '@/lib/utils';
import { ToolCard } from './ToolCard';

export const ToolListContent: React.FC = () => {
  const allTools = useToolStore((state) => state.tools);
  const { currentConversationId, conversationDetails } = useConversationStore();
  const getAgentByName = useAgentStore((state) => state.getAgentByName);
  const [searchQuery, setSearchQuery] = React.useState('');

  // 获取当前会话的可用工具
  const availableToolNames = React.useMemo(() => {
    if (!currentConversationId) return null;

    const conversation = conversationDetails[currentConversationId];
    if (!conversation) return null;

    const agent = getAgentByName(conversation.agent_name);
    return agent?.tool_names || null;
  }, [currentConversationId, conversationDetails, getAgentByName]);

  // 过滤工具
  const filteredTools = React.useMemo(() => {
    if (!searchQuery) return allTools;
    const query = searchQuery.toLowerCase();
    return allTools.filter(
      (tool) =>
        tool.name.toLowerCase().includes(query) ||
        tool.description.toLowerCase().includes(query)
    );
  }, [allTools, searchQuery]);

  // 分类工具：可用和不可用
  const { availableTools, unavailableTools } = React.useMemo(() => {
    if (availableToolNames === null) {
      return {
        availableTools: [],
        unavailableTools: filteredTools,
      };
    }

    return {
      availableTools: filteredTools.filter((tool) => availableToolNames.includes(tool.name)),
      unavailableTools: filteredTools.filter((tool) => !availableToolNames.includes(tool.name)),
    };
  }, [filteredTools, availableToolNames]);

  return (
    <div className="flex flex-col h-150">
      {/* 搜索框 */}
      <div className="relative w-full mb-4">
        <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
        <Input
          placeholder="搜索工具..."
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          className="pl-9 w-full"
        />
      </div>

      {/* 工具列表容器 */}
      <div className="flex-1 overflow-y-auto overflow-x-hidden pr-2 custom-scrollbar space-y-4 w-full">
        {filteredTools.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-12 text-center">
            <p className="text-sm text-muted-foreground">
              {searchQuery ? '没有找到匹配的工具' : '暂无工具'}
            </p>
          </div>
        ) : (
          <>
            {/* 可用工具列表 */}
            {availableTools.length > 0 && (
              <div className="space-y-3">
                <div className="flex items-center gap-2 py-2">
                  <div className="h-2 w-2 rounded-full bg-primary" />
                  <h3 className="text-sm font-medium">
                    当前 Agent 可用工具 ({availableTools.length})
                  </h3>
                </div>
                <div className="space-y-2">
                  {availableTools.map((tool) => (
                    <ToolCard
                      key={tool.name}
                      tool={tool}
                    />
                  ))}
                </div>
              </div>
            )}

            {/* 不可用工具列表 */}
            {unavailableTools.length > 0 && (
              <div className={cn('space-y-3', availableTools.length > 0 && 'pt-4 border-t')}>
                <div className="flex items-center gap-2 py-2">
                  <div className="h-2 w-2 rounded-full bg-muted-foreground" />
                  <h3 className="text-sm font-medium">
                    {availableToolNames !== null ? '其他工具' : '所有工具'} ({unavailableTools.length})
                  </h3>
                </div>
                <div className="space-y-2">
                  {unavailableTools.map((tool) => (
                    <ToolCard
                      key={tool.name}
                      tool={tool}
                    />
                  ))}
                </div>
              </div>
            )}
          </>
        )}
      </div>

      {/* 统计信息 */}
      <div className="text-xs text-muted-foreground text-center pt-2 border-t">
        共 {allTools.length} 个工具
        {availableToolNames !== null && ` · 当前可用 ${availableToolNames.length} 个`}
      </div>
    </div>
  );
};
