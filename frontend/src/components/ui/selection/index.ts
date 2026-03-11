/**
 * Selection 组件模块
 * 提供选择对话框、卡片和相关工具函数
 */

// 组件
export { SelectionCard } from "./SelectionCard"
export { SelectionDialog } from "./SelectionDialog"

// 类型
export type { SelectionItem, CollapsibleField } from "./types"
export type { SelectionCardProps } from "./SelectionCard"
export type { SelectionDialogProps } from "./SelectionDialog"

// 工具函数
export {
  toolToSelectionItem,
  skillToSelectionItem,
  contextProviderToSelectionItem,
  toolsToSelectionItems,
  skillsToSelectionItems,
  contextProvidersToSelectionItems,
} from "./utils"
