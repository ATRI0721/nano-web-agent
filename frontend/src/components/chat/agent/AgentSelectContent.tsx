import * as React from "react";
import { Plus, Edit, Trash2, Info } from "lucide-react";
import { Button } from "@/components/ui/button";
import type { Agent } from '@/types/agent';
import ItemSelectContent from "@/components/ui/ItemSelectDialog";

interface AgentSelectContentProps {
  allAgents: Agent[];
  userEmail: string;
  onSelectAgent: (agentName: string) => void;
  onEditAgent: (agent: Agent) => void;
  onDeleteAgent: (agent: Agent) => void;
  onViewAgent: (agent: Agent) => void;
  onCreateAgent: () => void;
}

const AgentSelectContent: React.FC<AgentSelectContentProps> = ({
  allAgents,
  userEmail,
  onSelectAgent,
  onEditAgent,
  onDeleteAgent,
  onViewAgent,
  onCreateAgent,
}) => {
  return (
    <ItemSelectContent<Agent>
      options={{
        title: 'Select Agent',
        description: '选择一个 AI Agent 来处理您的对话',
        groups: [
          {
            id: 'system',
            label: 'System Agents',
            items: allAgents.filter(agent => agent.type === 'builtin'),
            defaultExpanded: true,
          },
          {
            id: 'custom',
            label: 'Custom Agents',
            items: allAgents.filter(agent => agent.type === 'custom'),
            defaultExpanded: true,
          },
        ],
        renderItem: (agent: Agent) => {
          const isCustom = agent.type === 'custom';
          const agentName = isCustom ? `${userEmail}:${agent.name}` : agent.name;

          return (
            <div
              key={agent.name}
              className="w-full flex flex-col p-3 rounded-lg hover:bg-gray-100 transition-colors text-left group"
            >
              <div className="flex items-center justify-between gap-2">
                <div
                  className="flex-1 flex flex-col items-start cursor-pointer"
                  onClick={(e) => {
                    e.preventDefault();
                    e.stopPropagation();
                    onSelectAgent(agentName);
                  }}
                >
                  <span className="font-medium text-sm wrap-break-word">{agent.name}</span>
                  <span className="text-xs text-gray-500 wrap-break-word line-clamp-2">{agent.description}</span>
                </div>
                {isCustom ? (
                  <div className="flex items-center gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
                    <Button
                      variant="ghost"
                      size="sm"
                      className="h-7 w-7 p-0"
                      onClick={(e) => {
                        e.preventDefault();
                        e.stopPropagation();
                        onEditAgent(agent);
                      }}
                    >
                      <Edit className="h-3.5 w-3.5" />
                    </Button>
                    <Button
                      variant="ghost"
                      size="sm"
                      className="h-7 w-7 p-0 text-destructive hover:text-destructive"
                      onClick={(e) => {
                        e.preventDefault();
                        e.stopPropagation();
                        onDeleteAgent(agent);
                      }}
                    >
                      <Trash2 className="h-3.5 w-3.5" />
                    </Button>
                  </div>
                ) : (
                  <div className="flex items-center gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
                    <Button
                      variant="ghost"
                      size="sm"
                      className="h-7 w-7 p-0"
                      onClick={(e) => {
                        e.preventDefault();
                        e.stopPropagation();
                        onViewAgent(agent);
                      }}
                    >
                      <Info className="h-3.5 w-3.5" />
                    </Button>
                  </div>
                )}
              </div>
            </div>
          );
        },
        onCreate: onCreateAgent,
        createButtonText: 'Create New Agent',
        createButtonIcon: <Plus className="h-4 w-4 mr-2" />,
      }}
    />
  );
};

export default AgentSelectContent;
