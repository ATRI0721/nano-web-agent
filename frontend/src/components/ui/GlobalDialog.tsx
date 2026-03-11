import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog';
import { useUIStore } from '@/stores/uiStore';

export const GlobalDialog = () => {
  // 获取栈顶元素
  const { dialogStack, popDialog } = useUIStore();

  // 获取当前应该显示的弹窗配置（栈顶）
  const currentDialog = dialogStack.length > 0
    ? dialogStack[dialogStack.length - 1]
    : null;

  // 如果栈为空，不渲染
  if (!currentDialog) return null;

  // 处理关闭：调用 popDialog 即可
  const handleOpenChange = (open: boolean) => {
    if (!open) {
      popDialog();
    }
  };

  return (
    // 始终只渲染这一个 Dialog，其内容由 currentDialog 决定
    <Dialog open={true} onOpenChange={handleOpenChange}>
      <DialogContent>
        {currentDialog.title && (
          <DialogHeader>
            <DialogTitle>{currentDialog.title}</DialogTitle>
          </DialogHeader>
        )}
        <div className="py-4 w-full overflow-hidden px-1">
          {currentDialog.context}
        </div>
      </DialogContent>
    </Dialog>
  );
};
