import * as React from "react";
import { Plus, Edit, Trash2, Info } from "lucide-react";
import { Button } from "@/components/ui/button";
import type { ContextBuilder } from '@/types/context';
import ItemSelectContent from "@/components/ui/ItemSelectDialog";

interface ContextBuilderSelectDialogProps {
  allContextBuilders: ContextBuilder[];
  userEmail: string;
  onSelect: (builderName: string) => void;
  onEdit: (builder: ContextBuilder) => void;
  onDelete: (builder: ContextBuilder) => void;
  onView: (builder: ContextBuilder) => void;
  onCreate: () => void;
}

const ContextBuilderSelectDialog: React.FC<ContextBuilderSelectDialogProps> = ({
  allContextBuilders,
  userEmail,
  onSelect,
  onEdit,
  onDelete,
  onView,
  onCreate,
}) => {
  return (
    <ItemSelectContent<ContextBuilder>
      options={{
        title: 'Select Context Builder',
        description: '选择一个 Context Builder 来管理对话上下文',
        groups: [
          {
            id: 'system',
            label: 'System Builders',
            items: allContextBuilders.filter(builder => builder.type === 'builtin'),
            defaultExpanded: true,
          },
          {
            id: 'custom',
            label: 'Custom Builders',
            items: allContextBuilders.filter(builder => builder.type === 'custom'),
            defaultExpanded: true,
          },
        ],
        renderItem: (builder: ContextBuilder) => {
          const isCustom = builder.type === 'custom';
          const fullBuilderName = isCustom ? `${userEmail}:${builder.name}` : builder.name;

          return (
            <div
              key={builder.name}
              className="w-full flex flex-col p-3 rounded-lg hover:bg-gray-100 transition-colors text-left group"
            >
              <div className="flex items-center justify-between gap-2">
                <div
                  className="flex-1 flex flex-col items-start cursor-pointer"
                  onClick={(e) => {
                    e.preventDefault();
                    e.stopPropagation();
                    onSelect(fullBuilderName);
                  }}
                >
                  <span className="font-medium text-sm wrap-break-word">{builder.name}</span>
                  <span className="text-xs text-gray-500 wrap-break-word line-clamp-2">{builder.description}</span>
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
                        onEdit(builder);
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
                        onDelete(builder);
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
                        onView(builder);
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
        onCreate: onCreate,
        createButtonText: 'Create New Builder',
        createButtonIcon: <Plus className="h-4 w-4 mr-2" />,
      }}
    />
  );
};

export default ContextBuilderSelectDialog;
