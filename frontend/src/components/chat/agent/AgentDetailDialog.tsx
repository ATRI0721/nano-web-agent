import * as React from "react";
import {
  DialogHeader,
  DialogTitle,
  DialogDescription,
} from "@/components/ui/dialog";
import copyIcon from "@/assets/copy.svg";
import type { Agent } from '@/types/agent';

interface AgentDetailContentProps {
  agent: Agent;
}

const AgentDetailContent: React.FC<AgentDetailContentProps> = ({ agent }) => {
  const handleCopy = () => {
    if (agent?.system_prompt) {
      navigator.clipboard.writeText(agent.system_prompt);
    }
  };

  return (
    <>
      <DialogHeader>
        <DialogTitle>Agent: {agent.name}</DialogTitle>
        <DialogDescription>
          查看 Agent 的详细配置、系统提示词和可用工具
        </DialogDescription>
      </DialogHeader>
      <div className="flex flex-col gap-4 mt-4">
        <div>
          <div className="text-xs font-medium text-gray-500 mb-1">Description</div>
          <div className="text-sm max-h-20 overflow-y-auto wrap-break-word">{agent.description}</div>
        </div>
        <div className="relative group">
          <div className="flex items-center justify-between mb-1">
            <div className="text-xs font-medium text-gray-500">System Prompt</div>
            <button
              onClick={handleCopy}
              className="opacity-0 group-hover:opacity-100 p-1 hover:bg-gray-200 rounded transition-opacity cursor-pointer"
              title="Copy to clipboard"
            >
              <img src={copyIcon} alt="Copy" className="w-3.5 h-3.5 pointer-events-none" draggable={false} />
            </button>
          </div>
          <div className="bg-gray-50 p-3 rounded-md border border-gray-200">
            <div className="text-sm wrap-break-word whitespace-pre-wrap max-h-40 overflow-y-auto">
              {agent.system_prompt}
            </div>
          </div>
        </div>
        <div>
          <div className="text-xs font-medium text-gray-500 mb-1">Tools</div>
          <div className="text-sm max-h-20 overflow-y-auto wrap-break-word">{agent.tool_names.join(", ") || "None"}</div>
        </div>
        <div>
          <div className="text-xs font-medium text-gray-500 mb-1">Skills</div>
          <div className="text-sm max-h-20 overflow-y-auto wrap-break-word">{agent.skill_names.join(", ") || "None"}</div>
        </div>
      </div>
    </>
  );
};

export default AgentDetailContent;
