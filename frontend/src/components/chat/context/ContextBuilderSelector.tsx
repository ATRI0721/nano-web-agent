import * as React from "react";
import { ChevronDown, Edit, Trash2 } from "lucide-react";
import contextIcon from "@/assets/context.svg";
import { useContextBuilderStore } from '@/stores/contextBuilderStore';
import { useConversationStore } from '@/stores/conversationStore';
import { useUIStore } from '@/stores/uiStore';
import { useAuthStore } from "@/stores";
import { contextBuilderService } from '@/services/contextBuilderService';
import ContextBuilderDetailContent from './ContextBuilderDetailDialog';
import ContextBuilderFormContent from './ContextBuilderFormDialog';
import ContextBuilderSelectDialog from './ContextBuilderSelectDialog';
import { Button } from '@/components/ui/button';
import type { ContextBuilder } from '@/types/context';

const ContextBuilderSelector: React.FC = () => {
  const { getAllContextBuilders, getContextBuilderByName } = useContextBuilderStore();
  const { currentConversationId, conversationDetails } = useConversationStore();
  const { selectedContextBuilder, setSelectedContextBuilder, pushDialog, popDialog } = useUIStore();
  const { user } = useAuthStore();

  const allContextBuilders = getAllContextBuilders();

  if (!user) {
    return null;
  }
  const userEmail = user.email;

  // 获取当前显示的 context builder
  const getCurrentContextBuilder = (): ContextBuilder | null => {
    if (currentConversationId) {
      // 如果有当前会话，从会话中获取 context builder
      const conversation = conversationDetails[currentConversationId];
      if (conversation) {
        return getContextBuilderByName(conversation.context_builder_name) || null;
      }
    }
    // 如果没有当前会话，使用选中的 context builder
    if (selectedContextBuilder) {
      return getContextBuilderByName(selectedContextBuilder) || null;
    }
    return null;
  };

  const currentContextBuilder = getCurrentContextBuilder();

  const handleSelectContextBuilder = (builderName: string) => {
    setSelectedContextBuilder(builderName);
    popDialog();
  };

  const handleButtonClick = () => {
    if (currentConversationId && currentContextBuilder) {
      // 有会话时，点击显示 context builder 详情
      const canEdit = currentContextBuilder.type === 'custom';
      pushDialog({
        context: (
          <div className="flex flex-col gap-4">
            <ContextBuilderDetailContent contextBuilder={currentContextBuilder} />
            {canEdit && (
              <div className="flex justify-end gap-2 pt-4 border-t">
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => handleEditContextBuilder(currentContextBuilder)}
                >
                  <Edit className="h-4 w-4 mr-2" />
                  Edit
                </Button>
                <Button
                  variant="destructive"
                  size="sm"
                  onClick={() => handleDeleteContextBuilder(currentContextBuilder)}
                >
                  <Trash2 className="h-4 w-4 mr-2" />
                  Delete
                </Button>
              </div>
            )}
          </div>
        ),
      });
    } else {
      // 没有会话时，点击显示 context builder 选择器
      pushDialog({
        context: (
          <ContextBuilderSelectDialog
            allContextBuilders={allContextBuilders}
            userEmail={userEmail}
            onSelect={(builderName) => {
              handleSelectContextBuilder(builderName);
            }}
            onEdit={handleEditContextBuilder}
            onDelete={handleDeleteContextBuilder}
            onView={handleViewContextBuilder}
            onCreate={handleCreateContextBuilder}
          />
        ),
      });
    }
  };

  const handleCreateContextBuilder = () => {
    pushDialog({
      context: (
        <ContextBuilderFormContent
          onSuccess={() => {
            popDialog();
            // 重新加载数据
            contextBuilderService.initialize();
          }}
          onCancel={() => popDialog()}
        />
      ),
    });
  };

  const handleEditContextBuilder = (builder: ContextBuilder) => {
    // 先关闭当前对话框
    popDialog();

    // 延迟显示编辑对话框，确保上一个对话框完全关闭
    setTimeout(() => {
      pushDialog({
        context: (
          <ContextBuilderFormContent
            title="Edit Context Builder"
            description="Edit the context builder configuration"
            submitButtonText="Save Changes"
            initialValues={{
              name: builder.name,
              description: builder.description,
              provider_names: builder.provider_names,
              provider_configs: builder.provider_configs,
            }}
            disabledFields={['name']}
            onSubmit={async (data) => {
              await contextBuilderService.updateContextBuilder(builder.name, {
                description: data.description,
                provider_names: data.provider_names,
                provider_configs: data.provider_configs,
              });
            }}
            onSuccess={() => {
              popDialog();
              // 重新加载数据
              contextBuilderService.initialize();
            }}
            onCancel={() => popDialog()}
          />
        ),
      });
    }, 100);
  };

  const handleViewContextBuilder = (builder: ContextBuilder) => {
    pushDialog({
      context: (
        <ContextBuilderFormContent
          initialValues={{
            name: builder.name,
            description: builder.description,
            provider_names: builder.provider_names,
            provider_configs: builder.provider_configs,
          }}
          disabledFields={['name', 'description', 'provider_names', 'provider_configs']}
          title={`Context Builder: ${builder.name}`}
          description="View builtin context builder configuration (read-only)"
          submitButtonText="Close"
          onSubmit={async () => {}}
          onSuccess={() => popDialog()}
          onCancel={() => popDialog()}
        />
      ),
    });
  };

  const handleDeleteContextBuilder = async (builder: ContextBuilder) => {
    // 先关闭当前对话框
    popDialog();

    // 延迟显示确认对话框，确保上一个对话框完全关闭
    setTimeout(() => {
      const confirmed = confirm(`Are you sure you want to delete "${builder.name}"?`);
      if (!confirmed) {
        // 如果取消，重新显示详情对话框
        pushDialog({
          context: (
            <div className="flex flex-col gap-4">
              <ContextBuilderDetailContent contextBuilder={builder} />
              <div className="flex justify-end gap-2 pt-4 border-t">
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => handleEditContextBuilder(builder)}
                >
                  <Edit className="h-4 w-4 mr-2" />
                  Edit
                </Button>
                <Button
                  variant="destructive"
                  size="sm"
                  onClick={() => handleDeleteContextBuilder(builder)}
                >
                  <Trash2 className="h-4 w-4 mr-2" />
                  Delete
                </Button>
              </div>
            </div>
          ),
        });
        return;
      }

      contextBuilderService.deleteContextBuilder(builder.name)
        .then(() => {
          // 重新加载数据
          return contextBuilderService.initialize();
        })
        .catch((error) => {
          console.error('Failed to delete context builder:', error);
          alert('Failed to delete context builder. Please try again.');
        });
    }, 100);
  };

  // 统一的 button
  const triggerButton = (
    <button
      onClick={handleButtonClick}
      className="cursor-pointer select-none flex items-center gap-1.5 px-3 py-1.5 rounded-md hover:bg-gray-100 transition-colors text-sm font-medium text-gray-700 w-48"
    >
      <img src={contextIcon} alt="Context" className="w-4 h-4 pointer-events-none" draggable={false} />
      <span className="truncate mx-auto">{currentContextBuilder?.name || 'Select Context'}</span>
      <ChevronDown className="h-4 w-4" />
    </button>
  );

  // 所有情况下都只返回触发按钮，对话框通过 dialog-provider 管理
  return triggerButton;
};

export default ContextBuilderSelector;
