import * as React from "react";
import {
  DialogHeader,
  DialogTitle,
  DialogDescription,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { ChevronRight } from "lucide-react";

// 统一的动画时间配置（毫秒）
const ANIMATION_DURATION = 100;

export interface SelectGroup<T = any> {
  id: string;
  label: string;
  items: T[];
  defaultExpanded?: boolean;
}

export interface SelectDialogOptions<T = any> {
  title: string;
  description?: string;
  groups: SelectGroup<T>[];
  renderItem: (item: T) => React.ReactNode;
  onCreate?: () => void;
  createButtonText?: string;
  createButtonIcon?: React.ReactNode;
}

interface ItemSelectContentProps<T = any> {
  options: SelectDialogOptions<T>;
}

function ItemSelectContent<T = any>({
  options,
}: ItemSelectContentProps<T>) {
  const {
    title,
    description,
    groups,
    renderItem,
    onCreate,
    createButtonText = "Create New",
    createButtonIcon,
  } = options;

  // 为每个组管理展开状态
  const [expandedStates, setExpandedStates] = React.useState<
    Record<string, boolean>
  >(() => {
    const initialStates: Record<string, boolean> = {};
    groups.forEach((group) => {
      initialStates[group.id] = group.defaultExpanded ?? true;
    });
    return initialStates;
  });

  const toggleGroup = (groupId: string) => {
    setExpandedStates((prev) => ({
      ...prev,
      [groupId]: !prev[groupId],
    }));
  };


  return (
    <>
      <DialogHeader>
        <DialogTitle>{title}</DialogTitle>
        {description && <DialogDescription>{description}</DialogDescription>}
      </DialogHeader>
      <div className="flex flex-col gap-2 mt-2 max-h-[60vh] overflow-y-auto">
        {onCreate && (
          <Button variant="outline" className="w-full" onClick={onCreate}>
            {createButtonIcon}
            {createButtonText}
          </Button>
        )}

        {groups.map((group) => (
          <div key={group.id} className="flex flex-col gap-2 mt-2">
            <button
              onClick={() => toggleGroup(group.id)}
              className="flex items-center gap-2 text-xs font-semibold text-gray-500 uppercase px-3 hover:text-gray-700 transition-colors cursor-pointer w-full"
            >
              <ChevronRight
                className={`h-4 w-4 transition-transform duration-[${ANIMATION_DURATION}ms] ${
                  expandedStates[group.id] ? "rotate-90" : ""
                }`}
              />
              {group.label}
            </button>
            <div
              className={`overflow-hidden transition-all duration-[${ANIMATION_DURATION}ms] ease-in-out ${
                expandedStates[group.id]
                  ? "max-h-[1000px] opacity-100"
                  : "max-h-0 opacity-0"
              }`}
            >
              <div className="flex flex-col gap-2">
                {group.items.map((item, index) => (
                  <React.Fragment key={index}>
                    {renderItem(item)}
                  </React.Fragment>
                ))}
              </div>
            </div>
          </div>
        ))}
      </div>
    </>
  );
}

export default ItemSelectContent;
