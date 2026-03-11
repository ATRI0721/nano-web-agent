# Selection 组件模块

## 📁 结构说明

```
selection/
├── index.ts                    # 统一导出入口
├── types.ts                    # 类型定义
├── SelectionCard.tsx           # 选择卡片组件
├── SelectionDialog.tsx         # 选择对话框组件
├── utils.ts                    # 工具函数
└── README.md                   # 说明文档
```

## 🎯 组件介绍

### SelectionCard
带复选框的选择卡片组件，支持可折叠字段展示。

**Props:**
- `id`: string - 唯一标识符
- `title`: string - 标题
- `description`: string - 描述信息
- `selected`: boolean - 是否选中
- `onSelectedChange`: (selected: boolean) => void - 选中状态变化回调
- `collapsibleFields`: CollapsibleField[] - 可折叠字段
- `className`: string - 自定义样式类名

### SelectionDialog
选择对话框组件，支持搜索、拖拽排序、可折叠字段等功能。

**Props:**
- `open`: boolean - 对话框是否打开
- `onOpenChange`: (open: boolean) => void - 打开状态变化回调
- `title`: string - 对话框标题
- `description`: string - 对话框描述
- `items`: SelectionItem[] - 可选项列表
- `onConfirm`: (selectedItems: SelectionItem[]) => void - 确认选择回调
- `showSearch`: boolean - 是否显示搜索框
- `searchPlaceholder`: string - 搜索框占位符
- `listHeight`: string - 列表高度
- `className`: string - 自定义样式类名

## 🔧 工具函数

### 转换函数
- `toolToSelectionItem(tool: Tool): SelectionItem` - 将 Tool 转换为 SelectionItem
- `skillToSelectionItem(skill: Skill): SelectionItem` - 将 Skill 转换为 SelectionItem
- `contextProviderToSelectionItem(provider: ContextProvider): SelectionItem` - 将 ContextProvider 转换为 SelectionItem

### 批量转换函数
- `toolsToSelectionItems(tools: Tool[]): SelectionItem[]` - 批量转换 Tools
- `skillsToSelectionItems(skills: Skill[]): SelectionItem[]` - 批量转换 Skills
- `contextProvidersToSelectionItems(providers: ContextProvider[]): SelectionItem[]` - 批量转换 ContextProviders

## 📦 使用示例

### 基础使用
```tsx
import { SelectionDialog } from "@/components/ui/selection"

function MyComponent() {
  const [open, setOpen] = useState(false)
  const items: SelectionItem[] = [
    {
      id: "1",
      title: "项目1",
      description: "这是项目1的描述",
    },
  ]

  return (
    <SelectionDialog
      open={open}
      onOpenChange={setOpen}
      title="选择项目"
      items={items}
      onConfirm={(selectedItems) => {
        console.log("选中项:", selectedItems)
      }}
    />
  )
}
```

### 使用工具函数
```tsx
import {
  SelectionDialog,
  toolsToSelectionItems,
  skillsToSelectionItems,
} from "@/components/ui/selection"

function AgentConfig() {
  const tools: Tool[] = [...]
  const skills: Skill[] = [...]

  return (
    <>
      <SelectionDialog
        open={toolDialogOpen}
        onOpenChange={setToolDialogOpen}
        title="选择工具"
        items={toolsToSelectionItems(tools)}
        onConfirm={handleToolConfirm}
      />
      <SelectionDialog
        open={skillDialogOpen}
        onOpenChange={setSkillDialogOpen}
        title="选择技能"
        items={skillsToSelectionItems(skills)}
        onConfirm={handleSkillConfirm}
      />
    </>
  )
}
```

### 使用 SelectionCard
```tsx
import { SelectionCard } from "@/components/ui/selection"

function ItemSelector() {
  const [selected, setSelected] = useState(false)

  return (
    <SelectionCard
      id="item-1"
      title="示例项目"
      description="这是一个示例项目"
      selected={selected}
      onSelectedChange={setSelected}
      collapsibleFields={[
        {
          key: "details",
          label: "详细信息",
          content: <div>详细内容...</div>,
        },
      ]}
    />
  )
}
```

## 🎨 特性

- ✅ 统一的类型定义，避免重复
- ✅ 模块化的文件组织
- ✅ 清晰的导出结构
- ✅ 支持搜索、拖拽排序
- ✅ 支持可折叠字段
- ✅ 响应式设计
- ✅ TypeScript 类型安全

## 📝 类型定义

```typescript
interface CollapsibleField {
  key: string
  label: string
  content: React.ReactNode
  defaultOpen?: boolean
}

interface SelectionItem {
  id: string
  title: string
  description?: string
  collapsibleFields?: CollapsibleField[]
}
```

## 🔄 更新日志

### 2024-03-08
- 重新整理了 selection 组件的文件结构
- 统一了类型定义，避免重复
- 将工具函数和类型定义分离到独立文件
- 创建了统一的导出入口
- 更新了所有引用这些组件的文件
