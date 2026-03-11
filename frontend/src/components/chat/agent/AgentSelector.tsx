import * as React from "react";
import { ChevronDown } from "lucide-react";
import agentIcon from "@/assets/agent.svg";
import { useAgentStore } from '@/stores/agentStore';
import { useConversationStore } from '@/stores/conversationStore';
import { useUIStore } from '@/stores/uiStore';
import AgentDetailContent from './AgentDetailDialog';
import AgentFormContent from './AgentFormDialog';
import AgentSelectContent from './AgentSelectContent';
import type { Agent } from '@/types/agent';
import { useAuthStore } from "@/stores";
import { agentService } from '@/services/agentService';

const AgentSelector: React.FC = () => {
  const { getAllAgents, getAgentByName } = useAgentStore();
  const { currentConversationId, conversationDetails } = useConversationStore();
  const { selectedAgent, setSelectedAgent, pushDialog, popDialog } = useUIStore();
  const { user } = useAuthStore();

  const allAgents = getAllAgents();

  if (!user) {
    return null;
  }
  const userEmail = user.email;

  // 获取当前显示的 agent
  const getCurrentAgent = (): Agent | null => {
    if (currentConversationId) {
      // 如果有当前会话，从会话中获取 agent
      const conversation = conversationDetails[currentConversationId];
      if (conversation) {
        return getAgentByName(conversation.agent_name) || null;
      }
    }
    // 如果没有当前会话，使用选中的 agent
    if (selectedAgent) {
      return getAgentByName(selectedAgent) || null;
    }
    return null;
  };

  const currentAgent = getCurrentAgent();

  const handleSelectAgent = (agentName: string) => {
    setSelectedAgent(agentName);
    popDialog();
  };

  const handleEditAgent = (agent: Agent) => {
    pushDialog({
      context: (
        <AgentFormContent
          initialValues={{
            name: agent.name,
            description: agent.description,
            system_prompt: agent.system_prompt,
            tool_names: agent.tool_names,
            skill_names: agent.skill_names,
          }}
          disabledFields={['name']}
          title="Edit Custom Agent"
          description="Edit your custom AI agent configuration"
          submitButtonText="Save Changes"
          onSubmit={async (data) => {
            // TODO: Implement update agent functionality
            console.log('Update agent:', data);
          }}
          onSuccess={() => {
            popDialog();
            window.location.reload();
          }}
          onCancel={() => popDialog()}
        />
      ),
    });
  };

  const handleDeleteAgent = async (agent: Agent) => {
    // 只允许删除自定义 agent
    if (agent.type !== 'custom') {
      return;
    }

    // 确认删除
    const confirmed = window.confirm(
      `Are you sure you want to delete agent "${agent.name}"? This action cannot be undone.`
    );
    if (!confirmed) {
      return;
    }

    try {
      await agentService.deleteCustomAgent(agent.name);
      popDialog();
      window.location.reload();
    } catch (error) {
      console.error('Failed to delete agent:', error);
      alert('Failed to delete agent. Please try again.');
    }
  };

  const handleViewAgent = (agent: Agent) => {
    pushDialog({
      context: (
        <AgentFormContent
          initialValues={{
            name: agent.name,
            description: agent.description,
            system_prompt: agent.system_prompt,
            tool_names: agent.tool_names,
            skill_names: agent.skill_names,
          }}
          disabledFields={['name', 'description', 'system_prompt', 'tool_names', 'skill_names']}
          title={`Agent: ${agent.name}`}
          description="View builtin agent configuration (read-only)"
          submitButtonText="Close"
          onSubmit={async () => {}}
          onSuccess={() => popDialog()}
          onCancel={() => popDialog()}
        />
      ),
    });
  };

  const handleButtonClick = () => {
    if (currentConversationId && currentAgent) {
      // 有会话时，点击显示 agent 详情
      pushDialog({
        context: <AgentDetailContent agent={currentAgent} />,
      });
    } else {
      // 没有会话时，点击显示 agent 选择器
      pushDialog({
        context: (
          <AgentSelectContent
            allAgents={allAgents}
            userEmail={userEmail}
            onSelectAgent={handleSelectAgent}
            onEditAgent={handleEditAgent}
            onDeleteAgent={handleDeleteAgent}
            onViewAgent={handleViewAgent}
            onCreateAgent={handleCreateAgent}
          />
        ),
      });
    }
  };

  const handleCreateAgent = () => {
    pushDialog({
      context: (
        <AgentFormContent
          onSuccess={() => {
            popDialog();
            window.location.reload();
          }}
          onCancel={() => popDialog()}
        />
      ),
    });
  };

  // 统一的 button
  const triggerButton = (
    <button
      onClick={handleButtonClick}
      className="cursor-pointer select-none flex items-center gap-1.5 px-3 py-1.5 rounded-md hover:bg-gray-100 transition-colors text-sm font-medium text-gray-700 w-48"
    >
      <img src={agentIcon} alt="Agent" className="w-4 h-4 pointer-events-none" draggable={false} />
      <span className="truncate mx-auto">{currentAgent?.name || 'Select Agent'}</span>
      <ChevronDown className="h-4 w-4" />
    </button>
  );

  // 所有情况下都只返回触发按钮，对话框通过 dialog-provider 管理
  return triggerButton;
};

export default AgentSelector;
