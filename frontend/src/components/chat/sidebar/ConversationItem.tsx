import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';
import dotIcon from '@/assets/dot.svg';
import penIcon from '@/assets/pen.svg';
import deleteIcon from '@/assets/delete.svg';

interface ConversationItemProps {
  id: string;
  title: string;
  lastMessage?: string;
  timestamp?: string;
  active?: boolean;
  onClick?: () => void;
  onRename?: () => void;
  onDelete?: () => void;
}

const ConversationItem = ({
  title,
  active = false,
  onClick,
  onRename,
  onDelete
}: ConversationItemProps) => {
  return (
    <div className="relative group">
      <div
        onClick={onClick}
        className={`w-full text-left px-3 py-2.5 rounded-lg transition-all cursor-pointer ${
          active
            ? "bg-primary-50 text-primary-700"
            : "hover:bg-gray-100 text-gray-700"
        }`}
      >
        <div className="flex items-start justify-between gap-2">
          <div className="flex-1 min-w-0">
            <div className="text-sm font-medium truncate">{title}</div>
          </div>
          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <button
                onClick={(e) => e.stopPropagation()}
                className="opacity-0 cursor-pointer group-hover:opacity-100 data-[state=open]:opacity-100 transition-opacity p-1 hover:bg-gray-200 rounded select-none"
              >
                <img
                  src={dotIcon}
                  alt="More"
                  className="w-4 h-4 pointer-events-none"
                  draggable={false}
                  onDragStart={(e) => e.preventDefault()}
                />
              </button>
            </DropdownMenuTrigger>
            <DropdownMenuContent
              align="end"
              className="min-w-[120px] border-gray-100"
            >
              <DropdownMenuItem
                onClick={(e) => {
                  e.stopPropagation();
                  onRename?.();
                }}
                className="flex items-center gap-2 cursor-pointer"
              >
                <img src={penIcon} alt="Rename" className="w-4 h-4" />
                <span>重命名</span>
              </DropdownMenuItem>
              <DropdownMenuItem
                onClick={(e) => {
                  e.stopPropagation();
                  onDelete?.();
                }}
                className="flex items-center gap-2 text-red-600 hover:text-red-700 cursor-pointer"
              >
                <img src={deleteIcon} alt="Delete" className="w-4 h-4" />
                <span>删除对话</span>
              </DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>
        </div>
      </div>
    </div>
  );
};

export default ConversationItem;
