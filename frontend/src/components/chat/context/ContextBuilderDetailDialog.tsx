import * as React from "react";
import {
  DialogHeader,
  DialogTitle,
  DialogDescription,
} from "@/components/ui/dialog";
import type { ContextBuilder } from '@/types/context';

interface ContextBuilderDetailContentProps {
  contextBuilder: ContextBuilder;
}

const ContextBuilderDetailContent: React.FC<ContextBuilderDetailContentProps> = ({ contextBuilder }) => {
  return (
    <>
      <DialogHeader>
        <DialogTitle>Context Builder: {contextBuilder.name}</DialogTitle>
        <DialogDescription>
          查看 Context Builder 的详细配置和提供商
        </DialogDescription>
      </DialogHeader>
      <div className="flex flex-col gap-4 mt-4">
        <div>
          <div className="text-xs font-medium text-gray-500 mb-1">Description</div>
          <div className="text-sm max-h-20 overflow-y-auto wrap-break-word">{contextBuilder.description}</div>
        </div>
        <div>
          <div className="text-xs font-medium text-gray-500 mb-1">Providers</div>
          <div className="text-sm max-h-20 overflow-y-auto wrap-break-word">{contextBuilder.provider_names.join(", ") || "None"}</div>
        </div>
        <div>
          <div className="text-xs font-medium text-gray-500 mb-1">Configs</div>
          <div className="bg-gray-50 p-3 rounded-md border border-gray-200">
            <div className="text-sm wrap-break-word whitespace-pre-wrap max-h-40 overflow-y-auto">
              {Object.keys(contextBuilder.provider_configs).length > 0
                ? JSON.stringify(contextBuilder.provider_configs, null, 2)
                : "None"}
            </div>
          </div>
        </div>
      </div>
    </>
  );
};

export default ContextBuilderDetailContent;
