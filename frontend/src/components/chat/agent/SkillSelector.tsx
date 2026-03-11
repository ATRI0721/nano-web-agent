import * as React from "react";
import { Button } from "@/components/ui/button";
import { Settings } from "lucide-react";
import { SelectionDialog, type SelectionItem } from "@/components/ui/selection";
import type { Skill } from "@/types/skill";

interface SkillSelectorProps {
  // 可用的 skills
  availableSkills: Skill[];
  // 当前选中的 skill names
  selectedSkillNames?: string[];
  // 选择回调
  onSelectionChange: (skillNames: string[]) => void;
  // 是否禁用
  disabled?: boolean;
  // 标题
  title?: string;
  // 描述
  description?: string;
}

export const SkillSelector: React.FC<SkillSelectorProps> = ({
  availableSkills,
  selectedSkillNames = [],
  onSelectionChange,
  disabled = false,
  title = "选择 Skills",
  description = "选择 Agent 可以使用的技能",
}) => {
  const [dialogOpen, setDialogOpen] = React.useState(false);

  // 将 skills 转换为 SelectionItem 格式
  const skillSelectionItems: SelectionItem[] = React.useMemo(() => {
    return availableSkills.map((skill) => {
      // 处理 content 显示
      const hasContent = skill.content && skill.content.length > 0;

      return {
        id: skill.name,
        title: skill.name,
        description: skill.description,
        collapsibleFields: hasContent ? [
          {
            key: "content",
            label: "技能内容",
            defaultOpen: false,
            content: (
              <div className="space-y-2">
                <div className="text-xs font-medium text-muted-foreground mb-2">
                  技能详细内容：
                </div>
                <pre className="text-xs bg-muted p-3 rounded-md overflow-x-auto whitespace-pre-wrap">
                  {skill.content}
                </pre>
              </div>
            ),
          },
        ] : undefined,
      };
    });
  }, [availableSkills]);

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
          {selectedSkillNames.length > 0
            ? `已选择 ${selectedSkillNames.length} 个 Skills`
            : "选择 Skills"}
        </Button>
        {selectedSkillNames.length > 0 && (
          <div className="flex flex-wrap gap-2">
            {selectedSkillNames.map((name) => (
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
        items={skillSelectionItems}
        onConfirm={handleConfirm}
        initialSelectedItemIds={selectedSkillNames}
        showSearch={true}
        searchPlaceholder="搜索 skills..."
        listHeight="400px"
      />
    </>
  );
};
