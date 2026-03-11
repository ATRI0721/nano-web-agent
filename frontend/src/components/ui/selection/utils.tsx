import type { Tool } from "@/types/tool";
import type { Skill } from "@/types/skill";
import type { ContextProvider } from "@/types/context"
import type { SelectionItem, CollapsibleField } from "./types"

/**
 * 将 Tool 转换为 SelectionItem
 */
export function toolToSelectionItem(tool: Tool): SelectionItem {
  const collapsibleFields: CollapsibleField[] = []

  // 如果有参数，添加为可折叠字段
  if (tool.parameters && Object.keys(tool.parameters).length > 0) {
    collapsibleFields.push({
      key: "parameters",
      label: "参数",
      defaultOpen: false,
      content: (
        <div className="space-y-2">
          {Object.entries(tool.parameters.properties || {}).map(
            ([paramName, param]) => (
              <div key={paramName} className="text-xs space-y-1">
                <div className="flex items-center gap-2">
                  <span className="font-mono font-medium text-primary">
                    {paramName}
                  </span>
                  <span className="text-muted-foreground">
                    {param.type}
                  </span>
                  {tool.parameters.required?.includes(paramName) && (
                    <span className="text-destructive">*</span>
                  )}
                </div>
                {param.description && (
                  <p className="text-muted-foreground">
                    {param.description}
                  </p>
                )}
              </div>
            )
          )}
        </div>
      ),
    })
  }

  return {
    id: tool.name,
    title: tool.name,
    description: tool.description,
    collapsibleFields,
  }
}

/**
 * 将 Skill 转换为 SelectionItem
 */
export function skillToSelectionItem(skill: Skill): SelectionItem {
  const collapsibleFields: CollapsibleField[] = []

  // 添加内容预览
  collapsibleFields.push({
    key: "content",
    label: "内容预览",
    defaultOpen: false,
    content: (
      <pre className="text-xs bg-muted p-2 rounded overflow-x-auto">
        {skill.content.slice(0, 500)}
        {skill.content.length > 500 && "..."}
      </pre>
    ),
  })

  // 添加元数据
  if (skill.metadata && Object.keys(skill.metadata).length > 0) {
    collapsibleFields.push({
      key: "metadata",
      label: "元数据",
      defaultOpen: false,
      content: (
        <div className="space-y-1">
          {Object.entries(skill.metadata).map(([key, value]) => (
            <div key={key} className="text-xs flex gap-2">
              <span className="font-medium text-muted-foreground">{key}:</span>
              <span className="font-mono">{String(value)}</span>
            </div>
          ))}
        </div>
      ),
    })
  }

  return {
    id: skill.name,
    title: skill.name,
    description: skill.description,
    collapsibleFields,
  }
}

/**
 * 将 ContextProvider 转换为 SelectionItem
 */
export function contextProviderToSelectionItem(
  provider: ContextProvider
): SelectionItem {
  const collapsibleFields: CollapsibleField[] = []

  // 如果有参数，添加为可折叠字段
  if (provider.parameters && Object.keys(provider.parameters).length > 0) {
    collapsibleFields.push({
      key: "parameters",
      label: "参数",
      defaultOpen: false,
      content: (
        <div className="space-y-2">
          {Object.entries(provider.parameters).map(([paramName, param]) => (
            <div key={paramName} className="text-xs space-y-1">
              <div className="flex items-center gap-2">
                <span className="font-mono font-medium text-primary">
                  {paramName}
                </span>
                <span className="text-muted-foreground">{param.type}</span>
              </div>
              {param.description && (
                <p className="text-muted-foreground">{param.description}</p>
              )}
            </div>
          ))}
        </div>
      ),
    })
  }

  return {
    id: provider.name,
    title: provider.name,
    description: provider.description,
    collapsibleFields,
  }
}

/**
 * 批量转换 Tools
 */
export function toolsToSelectionItems(tools: Tool[]): SelectionItem[] {
  return tools.map(toolToSelectionItem)
}

/**
 * 批量转换 Skills
 */
export function skillsToSelectionItems(skills: Skill[]): SelectionItem[] {
  return skills.map(skillToSelectionItem)
}

/**
 * 批量转换 ContextProviders
 */
export function contextProvidersToSelectionItems(
  providers: ContextProvider[]
): SelectionItem[] {
  return providers.map(contextProviderToSelectionItem)
}
