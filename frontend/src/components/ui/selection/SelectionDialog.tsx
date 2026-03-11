import * as React from "react"
import * as DialogPrimitive from "@radix-ui/react-dialog"
import { Search, X, ChevronUp, ChevronDown } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Input } from "@/components/ui/input"
import {
  Collapsible,
  CollapsibleTrigger,
  CollapsibleContent,
} from "@/components/ui/collapsible"
import { cn } from "@/lib/utils"
import type { SelectionItem } from "./types"

// 自定义DialogContent，添加overlay以阻止父级dialog的事件捕获
const CustomDialogContent = React.forwardRef<
  React.ElementRef<typeof DialogPrimitive.Content>,
  React.ComponentPropsWithoutRef<typeof DialogPrimitive.Content>
>(({ className, children, ...props }, ref) => (
  <DialogPrimitive.Portal>
    <DialogPrimitive.Overlay className="fixed inset-0 z-[59] bg-black/20 data-[state=open]:animate-in data-[state=closed]:animate-out data-[state=closed]:fade-out-0 data-[state=open]:fade-in-0" />
    <DialogPrimitive.Content
      ref={ref}
      className={cn(
        "fixed left-[50%] top-[50%] z-[60] grid w-full max-w-5xl translate-x-[-50%] translate-y-[-50%] gap-4 border bg-background p-6 shadow-lg duration-200 data-[state=open]:animate-in data-[state=closed]:animate-out data-[state=closed]:fade-out-0 data-[state=open]:fade-in-0 data-[state=closed]:zoom-out-95 data-[state=open]:zoom-in-95 data-[state=closed]:slide-out-to-left-1/2 data-[state=closed]:slide-out-to-top-[48%] data-[state=open]:slide-in-from-left-1/2 data-[state=open]:slide-in-from-top-[48%] sm:rounded-lg",
        className,
      )}
      onPointerDownOutside={(e) => e.preventDefault()}
      {...props}
    >
      {children}
      <DialogPrimitive.Close className="absolute right-4 top-4 rounded-sm opacity-70 ring-offset-background transition-opacity hover:opacity-100 focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2 disabled:pointer-events-none data-[state=open]:bg-accent data-[state=open]:text-muted-foreground cursor-pointer">
        <X className="h-4 w-4" />
        <span className="sr-only">Close</span>
      </DialogPrimitive.Close>
    </DialogPrimitive.Content>
  </DialogPrimitive.Portal>
))
CustomDialogContent.displayName = DialogPrimitive.Content.displayName

export interface SelectionDialogProps {
  open: boolean
  onOpenChange: (open: boolean) => void
  title: string
  description?: string
  items: SelectionItem[]
  onConfirm: (selectedItems: SelectionItem[]) => void
  showSearch?: boolean
  searchPlaceholder?: string
  listHeight?: string
  className?: string
  /** 当前已选择的项ID列表，用于初始化选择状态 */
  initialSelectedItemIds?: string[]
}

interface DraggableItemProps {
  item: SelectionItem
  onMoveUp: () => void
  onMoveDown: () => void
  onRemove: () => void
  isFirst: boolean
  isLast: boolean
  onDragStart: (e: React.DragEvent) => void
  onDragOver: (e: React.DragEvent) => void
  onDrop: (e: React.DragEvent) => void
  onDragEnd: () => void
  isDragging: boolean
  isDragOver: boolean
}

function DraggableItem({
  item,
  onMoveUp,
  onMoveDown,
  onRemove,
  isFirst,
  isLast,
  onDragStart,
  onDragOver,
  onDrop,
  onDragEnd,
  isDragging,
  isDragOver,
}: DraggableItemProps) {
  const [openCollapsibles, setOpenCollapsibles] = React.useState<
    Record<string, boolean>
  >({})
  const [descriptionExpanded, setDescriptionExpanded] = React.useState(false)
  const [isOverflowing, setIsOverflowing] = React.useState(false)
  const textRef = React.useRef<HTMLParagraphElement>(null)

  const toggleCollapsible = (key: string) => {
    setOpenCollapsibles((prev) => ({ ...prev, [key]: !prev[key] }))
  }

  // 检测文本是否溢出
  React.useEffect(() => {
    const checkOverflow = () => {
      if (textRef.current) {
        setIsOverflowing(
          textRef.current.scrollWidth > textRef.current.clientWidth
        )
      }
    }

    checkOverflow()
    // 监听窗口大小变化
    window.addEventListener('resize', checkOverflow)
    return () => window.removeEventListener('resize', checkOverflow)
  }, [item.description])

  return (
    <div className="relative">
      {/* 插入指示器 - 保持清晰可见 */}
      {isDragOver && !isDragging && (
        <div className="absolute -top-1.5 left-2 right-2 h-1 bg-primary rounded-full shadow-md shadow-primary/40 z-10" />
      )}

      <div
        className={cn(
          "group relative flex items-start gap-2 rounded-lg border border-border/40 bg-card p-3 transition-all duration-200 cursor-pointer",
          "shadow-sm hover:shadow-md hover:border-border/60",
          isDragging && [
            "opacity-60 scale-[1.02] cursor-grabbing",
            "shadow-2xl ring-2 ring-primary ring-offset-2 ring-offset-background",
            "z-20 border-primary/50",
          ],
          isDragOver &&
            !isDragging && ["border-primary bg-primary/5 shadow-inner"],
        )}
        draggable
        onDragStart={onDragStart}
        onDragOver={onDragOver}
        onDrop={onDrop}
        onDragEnd={onDragEnd}
      >
        {/* 拖动控制区域 */}
        <div className="flex flex-col gap-0.5 pt-1">
          <Button
            variant="ghost"
            size="sm"
            className="h-6 w-6 p-0 hover:bg-muted"
            onClick={onMoveUp}
            disabled={isFirst}
          >
            <ChevronUp className="h-3.5 w-3.5" />
          </Button>
          <Button
            variant="ghost"
            size="sm"
            className="h-6 w-6 p-0 hover:bg-muted"
            onClick={onMoveDown}
            disabled={isLast}
          >
            <ChevronDown className="h-3.5 w-3.5" />
          </Button>
        </div>

        {/* 拖拽手柄 - 双排布局 (Grid 2列) */}
        <div className="grid grid-cols-2 gap-0.5 pt-1.5">
          {[...Array(6)].map((_, i) => (
            <div
              key={i}
              className={cn(
                "w-1 h-1 rounded-full transition-colors",
                isDragging
                  ? "bg-primary"
                  : "bg-muted-foreground/40 group-hover:bg-primary/60",
              )}
            />
          ))}
        </div>

        <div className="flex-1 min-w-0">
          <h4 className="text-sm font-medium truncate">{item.title}</h4>
          {item.description && (
            <div className="text-xs text-muted-foreground">
              <div className="flex items-start gap-1">
                <p
                  ref={textRef}
                  className={
                    descriptionExpanded
                      ? "flex-1 whitespace-pre-wrap break-words"
                      : "flex-1 truncate"
                  }
                >
                  {item.description}
                </p>
                {isOverflowing && (
                  <button
                    onClick={(e) => {
                      e.stopPropagation()
                      setDescriptionExpanded(!descriptionExpanded)
                    }}
                    className="flex-shrink-0 text-muted-foreground hover:text-primary transition-colors mt-0.5"
                  >
                    {descriptionExpanded ? (
                      <ChevronUp className="h-3.5 w-3.5" />
                    ) : (
                      <ChevronDown className="h-3.5 w-3.5" />
                    )}
                  </button>
                )}
              </div>
            </div>
          )}

          {/* 可折叠内容区域 */}
          {item.collapsibleFields && item.collapsibleFields.length > 0 && (
            <div className="mt-2 space-y-1">
              {item.collapsibleFields.map((field) => (
                <Collapsible
                  key={field.key}
                  open={
                    openCollapsibles[field.key] ?? field.defaultOpen ?? false
                  }
                  onOpenChange={() => toggleCollapsible(field.key)}
                >
                  <CollapsibleTrigger className="w-full">
                    <div className="flex items-center gap-1 text-xs text-muted-foreground hover:text-foreground">
                      <span>{field.label}</span>
                    </div>
                  </CollapsibleTrigger>
                  <CollapsibleContent>
                    <div className="pl-2 border-l-2 border-muted">
                      {field.content}
                    </div>
                  </CollapsibleContent>
                </Collapsible>
              ))}
            </div>
          )}
        </div>

        <Button
          variant="ghost"
          size="sm"
          className="h-7 w-7 p-0 opacity-0 group-hover:opacity-100 transition-opacity flex-shrink-0 hover:bg-destructive/10 hover:text-destructive"
          onClick={onRemove}
        >
          <X className="h-3.5 w-3.5" />
        </Button>
      </div>
    </div>
  )
}

interface SelectableItemProps {
  item: SelectionItem
  onSelect: () => void
}

function SelectableItem({ item, onSelect }: SelectableItemProps) {
  const [openCollapsibles, setOpenCollapsibles] = React.useState<
    Record<string, boolean>
  >({})
  const [descriptionExpanded, setDescriptionExpanded] = React.useState(false)
  const [isOverflowing, setIsOverflowing] = React.useState(false)
  const textRef = React.useRef<HTMLParagraphElement>(null)

  const toggleCollapsible = (key: string) => {
    setOpenCollapsibles((prev) => ({
      ...prev,
      [key]: !prev[key],
    }))
  }

  // 检测文本是否溢出
  React.useEffect(() => {
    const checkOverflow = () => {
      if (textRef.current) {
        setIsOverflowing(
          textRef.current.scrollWidth > textRef.current.clientWidth
        )
      }
    }

    checkOverflow()
    // 监听窗口大小变化
    window.addEventListener('resize', checkOverflow)
    return () => window.removeEventListener('resize', checkOverflow)
  }, [item.description])

  return (
    <div className="group rounded-lg border border-border/40 bg-card shadow-sm hover:shadow hover:border-primary/40 transition-all">
      <div
        onClick={onSelect}
        className="w-full flex items-start gap-2 p-3 text-left cursor-pointer"
        role="button"
        tabIndex={0}
        onKeyDown={(e) => {
          if (e.key === 'Enter' || e.key === ' ') {
            e.preventDefault()
            onSelect()
          }
        }}
      >
        <div className="flex-1 min-w-0">
          <h4 className="text-sm font-medium truncate group-hover:text-primary transition-colors">
            {item.title}
          </h4>
          {item.description && (
            <div className="text-xs text-muted-foreground">
              <div className="flex items-start gap-1">
                <p
                  ref={textRef}
                  className={
                    descriptionExpanded
                      ? "flex-1 whitespace-pre-wrap break-words"
                      : "flex-1 truncate"
                  }
                >
                  {item.description}
                </p>
                {isOverflowing && (
                  <button
                    onClick={(e) => {
                      e.stopPropagation()
                      setDescriptionExpanded(!descriptionExpanded)
                    }}
                    className="flex-shrink-0 text-muted-foreground hover:text-primary transition-colors mt-0.5"
                  >
                    {descriptionExpanded ? (
                      <ChevronUp className="h-3.5 w-3.5" />
                    ) : (
                      <ChevronDown className="h-3.5 w-3.5" />
                    )}
                  </button>
                )}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* 可折叠内容区域 */}
      {item.collapsibleFields && item.collapsibleFields.length > 0 && (
        <div className="px-3 pb-2 space-y-1">
          {item.collapsibleFields.map((field) => (
            <Collapsible
              key={field.key}
              open={openCollapsibles[field.key] ?? field.defaultOpen ?? false}
              onOpenChange={() => toggleCollapsible(field.key)}
            >
              <CollapsibleTrigger className="w-full">
                <div className="flex items-center gap-1 text-xs text-muted-foreground hover:text-foreground">
                  <span>{field.label}</span>
                </div>
              </CollapsibleTrigger>
              <CollapsibleContent>
                <div className="pl-2 border-l-2 border-muted">
                  {field.content}
                </div>
              </CollapsibleContent>
            </Collapsible>
          ))}
        </div>
      )}
    </div>
  )
}

export function SelectionDialog({
  open,
  onOpenChange,
  title,
  description,
  items,
  onConfirm,
  showSearch = true,
  searchPlaceholder = "搜索...",
  listHeight = "400px",
  className,
  initialSelectedItemIds = [],
}: SelectionDialogProps) {
  const [searchQuery, setSearchQuery] = React.useState("")
  const [selectedItems, setSelectedItems] = React.useState<SelectionItem[]>([])
  const [draggedIndex, setDraggedIndex] = React.useState<number | null>(null)
  const [dragOverIndex, setDragOverIndex] = React.useState<number | null>(null)

  // 当对话框打开时，根据ID列表初始化选择状态
  React.useEffect(() => {
    if (open) {
      // 根据 id 数组找到对应的 items
      const initialItems = items.filter((item) =>
        initialSelectedItemIds.includes(item.id)
      )
      setSelectedItems(initialItems)
      setDraggedIndex(null)
      setDragOverIndex(null)
    }
  }, [open, initialSelectedItemIds, items])

  const filteredItems = React.useMemo(() => {
    if (!searchQuery) return items
    const query = searchQuery.toLowerCase()
    return items.filter(
      (item) =>
        item.title.toLowerCase().includes(query) ||
        item.description?.toLowerCase().includes(query),
    )
  }, [items, searchQuery])

  // 未选择的项 = 过滤后的项 - 已选择的项
  const availableItems = React.useMemo(() => {
    const selectedIds = new Set(selectedItems.map((item) => item.id))
    return filteredItems.filter((item) => !selectedIds.has(item.id))
  }, [filteredItems, selectedItems])

  const handleSelectItem = (item: SelectionItem) => {
    setSelectedItems([...selectedItems, item])
  }

  const handleRemoveItem = (itemId: string) => {
    setSelectedItems(selectedItems.filter((item) => item.id !== itemId))
  }

  const handleMoveUp = (index: number) => {
    if (index === 0) return
    const newSelected: SelectionItem[] = [...selectedItems]
    const temp = newSelected[index - 1]
    newSelected[index - 1] = newSelected[index]
    newSelected[index] = temp
    setSelectedItems(newSelected)
  }

  const handleMoveDown = (index: number) => {
    if (index === selectedItems.length - 1) return
    const newSelected: SelectionItem[] = [...selectedItems]
    const temp = newSelected[index]
    newSelected[index] = newSelected[index + 1]
    newSelected[index + 1] = temp
    setSelectedItems(newSelected)
  }

  // 拖拽处理函数
  const handleDragStart = (index: number) => (e: React.DragEvent) => {
    setDraggedIndex(index)
    e.dataTransfer.effectAllowed = "move"
  }

  const handleDragOver = (index: number) => (e: React.DragEvent) => {
    e.preventDefault()
    e.dataTransfer.dropEffect = "move"
    if (dragOverIndex !== index) {
      setDragOverIndex(index)
    }
  }

  const handleDrop = (index: number) => (e: React.DragEvent) => {
    e.preventDefault()
    if (draggedIndex === null || draggedIndex === index) return

    const newSelected = [...selectedItems]
    const [removed] = newSelected.splice(draggedIndex, 1)
    newSelected.splice(index, 0, removed)

    setSelectedItems(newSelected)
    setDraggedIndex(null)
    setDragOverIndex(null)
  }

  const handleDragEnd = () => {
    setDraggedIndex(null)
    setDragOverIndex(null)
  }

  const handleConfirm = () => {
    onConfirm(selectedItems)
    onOpenChange(false)
  }

  const handleCancel = () => {
    setSelectedItems([])
    onOpenChange(false)
  }

  return (
    <DialogPrimitive.Root open={open} onOpenChange={onOpenChange}>
      <CustomDialogContent
        className={cn("max-h-[90vh] flex flex-col", className)}
      >
        <div className="flex flex-col space-y-1.5 text-center sm:text-left">
          <div className="text-lg font-semibold leading-none tracking-tight">
            {title}
          </div>
          {description && (
            <div className="text-sm text-muted-foreground">{description}</div>
          )}
        </div>

        <div className="space-y-4 flex-1 min-h-0 flex flex-col">
          {showSearch && (
            <div className="relative">
              <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
              <Input
                placeholder={searchPlaceholder}
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="pl-9"
              />
            </div>
          )}

          <div className="grid grid-cols-2 gap-4 flex-1 min-h-0">
            {/* 已选择的项 */}
            <div className="flex flex-col h-full">
              <div className="flex items-center justify-between py-2">
                <h3 className="text-sm font-medium">
                  已选择 ({selectedItems.length})
                </h3>
              </div>
              <div
                className="space-y-2 overflow-y-auto overflow-x-hidden pr-2 custom-scrollbar"
                style={{ height: listHeight }}
              >
                {selectedItems.length === 0 ? (
                  <div className="flex flex-col items-center justify-center py-8 text-center border border-dashed rounded-lg">
                    <p className="text-sm text-muted-foreground">
                      未选择任何项目
                    </p>
                  </div>
                ) : (
                  selectedItems.map((item, index) => (
                    <DraggableItem
                      key={item.id}
                      item={item}
                      onMoveUp={() => handleMoveUp(index)}
                      onMoveDown={() => handleMoveDown(index)}
                      onRemove={() => handleRemoveItem(item.id)}
                      isFirst={index === 0}
                      isLast={index === selectedItems.length - 1}
                      onDragStart={handleDragStart(index)}
                      onDragOver={handleDragOver(index)}
                      onDrop={handleDrop(index)}
                      onDragEnd={handleDragEnd}
                      isDragging={draggedIndex === index}
                      isDragOver={dragOverIndex === index}
                    />
                  ))
                )}
              </div>
            </div>

            {/* 可选择的项 */}
            <div className="flex flex-col h-full">
              <div className="flex items-center justify-between py-2">
                <h3 className="text-sm font-medium">
                  可选项 ({availableItems.length})
                </h3>
              </div>
              <div
                className="space-y-2 overflow-y-auto overflow-x-hidden pr-2 custom-scrollbar"
                style={{ height: listHeight }}
              >
                {availableItems.length === 0 ? (
                  <div className="flex flex-col items-center justify-center py-8 text-center border border-dashed rounded-lg">
                    <p className="text-sm text-muted-foreground">没有可选项</p>
                  </div>
                ) : (
                  availableItems.map((item) => (
                    <SelectableItem
                      key={item.id}
                      item={item}
                      onSelect={() => handleSelectItem(item)}
                    />
                  ))
                )}
              </div>
            </div>
          </div>
        </div>

        <div className="flex flex-col-reverse sm:flex-row sm:justify-end sm:space-x-2 flex-shrink-0">
          <Button variant="outline" onClick={handleCancel}>
            取消
          </Button>
          <Button onClick={handleConfirm} disabled={selectedItems.length === 0}>
            确认选择 ({selectedItems.length})
          </Button>
        </div>
      </CustomDialogContent>
    </DialogPrimitive.Root>
  )
}
