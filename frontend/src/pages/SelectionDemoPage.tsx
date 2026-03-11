import { useState } from "react"
import { Button } from "@/components/ui/button"
import { SelectionDialog } from "@/components/ui/selection"
import type { SelectionItem } from "@/components/ui/selection"
import {
  toolsToSelectionItems,
  skillsToSelectionItems,
  contextProvidersToSelectionItems,
} from "@/components/ui/selection"
import type { Tool, Skill, ContextProvider } from "@/types"

// 示例数据
const mockTools: Tool[] = [
  {
    name: "web_search",
    description: "在互联网上搜索信息",
    parameters: {
      type: "object",
      properties: {
        query: {
          type: "string",
          description: "搜索查询关键词",
        },
        num_results: {
          type: "number",
          description: "返回结果数量",
          default: 10,
        },
      },
      required: ["query"],
    },
  },
  {
    name: "weather",
    description: "获取天气信息",
    parameters: {
      type: "object",
      properties: {
        location: {
          type: "string",
          description: "城市名称或坐标",
        },
        unit: {
          type: "string",
          description: "温度单位 (celsius 或 fahrenheit)",
          default: "celsius",
        },
      },
      required: ["location"],
    },
  },
]

const mockSkills: Skill[] = [
  {
    name: "code_review",
    description: "代码审查技能",
    content: `
# 代码审查技能

## 目标
对代码进行全面的审查，包括：
- 代码质量
- 安全性
- 性能
- 可维护性

## 步骤
1. 分析代码结构
2. 检查潜在问题
3. 提供改进建议
    `,
    metadata: {
      version: "1.0.0",
      author: "AI Assistant",
      category: "development",
    },
  },
  {
    name: "data_analysis",
    description: "数据分析技能",
    content: `
# 数据分析技能

## 功能
- 数据清洗
- 统计分析
- 可视化建议
    `,
    metadata: {
      version: "1.0.0",
      category: "analysis",
    },
  },
]

const mockContextProviders: ContextProvider[] = [
  {
    name: "history",
    description: "历史对话记录提供者",
    parameters: {
      max_tokens: {
        type: "number",
        description: "最大 token 数",
        default: 2000,
      },
      include_system_messages: {
        type: "boolean",
        description: "是否包含系统消息",
        default: false,
      },
    },
  },
  {
    name: "rag",
    description: "RAG 检索提供者",
    parameters: {
      collection_name: {
        type: "string",
        description: "向量数据库集合名称",
      },
      top_k: {
        type: "number",
        description: "返回的文档数量",
        default: 5,
      },
    },
  },
]

type SelectionType = "tools" | "skills" | "providers"

export function SelectionDemoPage() {
  const [openDialog, setOpenDialog] = useState<SelectionType | null>(null)
  const [selectedTools, setSelectedTools] = useState<string[]>([])
  const [selectedSkills, setSelectedSkills] = useState<string[]>([])
  const [selectedProviders, setSelectedProviders] = useState<string[]>([])

  const handleOpenDialog = (type: SelectionType) => {
    setOpenDialog(type)
  }

  const handleConfirmTools = (selectedItems: SelectionItem[]) => {
    setSelectedTools(selectedItems.map(item => item.id))
    console.log("确认选择 Tools:", selectedItems)
  }

  const handleConfirmSkills = (selectedItems: SelectionItem[]) => {
    setSelectedSkills(selectedItems.map(item => item.id))
    console.log("确认选择 Skills:", selectedItems)
  }

  const handleConfirmProviders = (selectedItems: SelectionItem[]) => {
    setSelectedProviders(selectedItems.map(item => item.id))
    console.log("确认选择 Providers:", selectedItems)
  }

  return (
    <div className="container mx-auto py-8 px-4">
      <div className="max-w-4xl mx-auto space-y-8">
        <div>
          <h1 className="text-3xl font-bold">选择对话框示例</h1>
          <p className="text-muted-foreground mt-2">
            演示如何使用 SelectionDialog 组件选择 Tools、Skills 和
            ContextProviders
          </p>
        </div>

        {/* Tools 选择 */}
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-xl font-semibold">Tools</h2>
              <p className="text-sm text-muted-foreground">
                选择可用的工具
              </p>
            </div>
            <Button onClick={() => handleOpenDialog("tools")}>
              选择 Tools ({selectedTools.length})
            </Button>
          </div>

          {selectedTools.length > 0 && (
            <div className="flex flex-wrap gap-2">
              {selectedTools.map((tool) => (
                <span
                  key={tool}
                  className="inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold transition-colors focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2"
                >
                  {tool}
                </span>
              ))}
            </div>
          )}
        </div>

        {/* Skills 选择 */}
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-xl font-semibold">Skills</h2>
              <p className="text-sm text-muted-foreground">
                选择可用的技能
              </p>
            </div>
            <Button onClick={() => handleOpenDialog("skills")}>
              选择 Skills ({selectedSkills.length})
            </Button>
          </div>

          {selectedSkills.length > 0 && (
            <div className="flex flex-wrap gap-2">
              {selectedSkills.map((skill) => (
                <span
                  key={skill}
                  className="inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold transition-colors focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2"
                >
                  {skill}
                </span>
              ))}
            </div>
          )}
        </div>

        {/* Context Providers 选择 */}
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-xl font-semibold">Context Providers</h2>
              <p className="text-sm text-muted-foreground">
                选择上下文提供者
              </p>
            </div>
            <Button onClick={() => handleOpenDialog("providers")}>
              选择 Providers ({selectedProviders.length})
            </Button>
          </div>

          {selectedProviders.length > 0 && (
            <div className="flex flex-wrap gap-2">
              {selectedProviders.map((provider) => (
                <span
                  key={provider}
                  className="inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold transition-colors focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2"
                >
                  {provider}
                </span>
              ))}
            </div>
          )}
        </div>

        {/* Tools Dialog */}
        <SelectionDialog
          open={openDialog === "tools"}
          onOpenChange={(open) => setOpenDialog(open ? "tools" : null)}
          title="选择 Tools"
          description="选择要启用的工具，这些工具可以被 Agent 使用"
          items={toolsToSelectionItems(mockTools)}
          onConfirm={handleConfirmTools}
          searchPlaceholder="搜索工具..."
        />

        {/* Skills Dialog */}
        <SelectionDialog
          open={openDialog === "skills"}
          onOpenChange={(open) => setOpenDialog(open ? "skills" : null)}
          title="选择 Skills"
          description="选择要启用的技能，这些技能定义了 Agent 的能力"
          items={skillsToSelectionItems(mockSkills)}
          onConfirm={handleConfirmSkills}
          searchPlaceholder="搜索技能..."
        />

        {/* Context Providers Dialog */}
        <SelectionDialog
          open={openDialog === "providers"}
          onOpenChange={(open) =>
            setOpenDialog(open ? "providers" : null)
          }
          title="选择 Context Providers"
          description="选择要启用的上下文提供者，这些提供者为对话提供上下文信息"
          items={contextProvidersToSelectionItems(mockContextProviders)}
          onConfirm={handleConfirmProviders}
          searchPlaceholder="搜索提供者..."
        />
      </div>
    </div>
  )
}
