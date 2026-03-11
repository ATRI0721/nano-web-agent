import * as React from "react";
import { Button } from "@/components/ui/button";
import { Settings } from "lucide-react";
import { SelectionDialog, type SelectionItem } from "@/components/ui/selection";
import type { Tool } from "@/types/tool";

interface ToolSelectorProps {
  // 可用的 tools
  availableTools: Tool[];
  // 当前选中的 tool names
  selectedToolNames?: string[];
  // 选择回调
  onSelectionChange: (toolNames: string[]) => void;
  // 是否禁用
  disabled?: boolean;
  // 标题
  title?: string;
  // 描述
  description?: string;
}

export const ToolSelector: React.FC<ToolSelectorProps> = ({
  availableTools,
  selectedToolNames = [],
  onSelectionChange,
  disabled = false,
  title = "选择 Tools",
  description = "选择 Agent 可以使用的工具",
}) => {
  const [dialogOpen, setDialogOpen] = React.useState(false);

  // 将 tools 转换为 SelectionItem 格式
  const toolSelectionItems: SelectionItem[] = React.useMemo(() => {
    return availableTools.map((tool) => {
      // 处理 properties 显示
      const hasProperties = tool.parameters.properties &&
        Object.keys(tool.parameters.properties).length > 0;

      const propertiesContent = hasProperties ? (
        <div className="space-y-2">
          <div className="text-xs font-medium text-muted-foreground mb-2">
            参数定义：
          </div>
          {Object.entries(tool.parameters.properties!).map(([paramName, paramDef]) => (
            <div key={paramName} className="space-y-1">
              <div className="flex items-center gap-2">
                <span className="font-mono text-xs bg-muted px-2 py-0.5 rounded">
                  {paramDef.type}
                </span>
                <span className="text-sm font-medium">{paramName}</span>
                {tool.parameters.required?.includes(paramName) && (
                  <span className="text-xs text-destructive">*</span>
                )}
              </div>
              {paramDef.description && (
                <div className="text-xs text-muted-foreground pl-1">
                  {paramDef.description}
                </div>
              )}
              {paramDef.default !== undefined && (
                <div className="text-xs text-muted-foreground pl-1">
                  默认值: {JSON.stringify(paramDef.default)}
                </div>
              )}
            </div>
          ))}
        </div>
      ) : (
        <div className="text-xs text-muted-foreground">
          此工具没有参数定义
        </div>
      );

      return {
        id: tool.name,
        title: tool.name,
        description: tool.description,
        collapsibleFields: hasProperties ? [
          {
            key: "parameters",
            label: `参数 (${Object.keys(tool.parameters.properties!).length})`,
            defaultOpen: false,
            content: propertiesContent,
          },
        ] : undefined,
      };
    });
  }, [availableTools]);

  const handleConfirm = (selectedItems: SelectionItem[]) => {
    // 提取选中项目的 ID 并保持顺序
    const newSelectedNames = selectedItems.map(item => item.id);
    onSelectionChange(newSelectedNames);
  };

  return (
    <>
      <div className="space-y-2">
        <Button
          type="button"
          variant="outline"
          className="w-full justify-start"
          onClick={() => setDialogOpen(true)}
          disabled={disabled}
        >
          <Settings className="mr-2 h-4 w-4" />
          {selectedToolNames.length > 0
            ? `已选择 ${selectedToolNames.length} 个 Tools`
            : "选择 Tools"}
        </Button>
        {selectedToolNames.length > 0 && (
          <div className="flex flex-wrap gap-2">
            {selectedToolNames.map((name) => (
              <div
                key={name}
                className="bg-primary/10 text-primary text-xs px-2 py-1 rounded-md font-mono"
              >
                {name}
              </div>
            ))}
          </div>
        )}
      </div>

      <SelectionDialog
        open={dialogOpen}
        onOpenChange={setDialogOpen}
        title={title}
        description={description}
        items={toolSelectionItems}
        onConfirm={handleConfirm}
        initialSelectedItemIds={selectedToolNames}
        showSearch={true}
        searchPlaceholder="搜索 tools..."
        listHeight="400px"
      />
    </>
  );
};
