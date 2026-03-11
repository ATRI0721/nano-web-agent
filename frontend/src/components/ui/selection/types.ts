/**
 * Selection 相关类型定义
 */

export interface CollapsibleField {
  key: string
  label: string
  content: React.ReactNode
  defaultOpen?: boolean
}

export interface SelectionItem {
  id: string
  title: string
  description?: string
  collapsibleFields?: CollapsibleField[]
}
