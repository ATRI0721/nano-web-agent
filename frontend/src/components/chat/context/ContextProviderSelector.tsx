import * as React from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Settings } from "lucide-react";
import { SelectionDialog, type SelectionItem } from "@/components/ui/selection";
import type { ProviderConfigs, ContextProviderListResponse } from "@/types/context";

// 无需配置的参数列表（这些参数会自动从上下文中获取）
const EXCLUDED_CONFIG_PARAMS = ["user_email"];

// 参数配置项组件 - 使用 React.memo 优化，只在配置值真正变化时重新渲染
interface ParameterFieldProps {
  paramName: string;
  paramConfig: { type: string; description?: string; default?: unknown };
  currentValue: unknown;
  onChange: (value: unknown) => void;
}

const ParameterField = React.memo<ParameterFieldProps>(({
  paramName,
  paramConfig,
  currentValue,
  onChange
}) => {
  // 将各种类型的值转换为字符串显示
  const displayValue = currentValue === ""
    ? ""
    : typeof currentValue === "object"
      ? JSON.stringify(currentValue, null, 2)
      : String(currentValue);

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const value = e.target.value;
    if (value === "" || value === (paramConfig.default?.toString() ?? "")) {
      onChange(undefined);
    } else {
      // 根据类型转换值
      let parsedValue: unknown = value;
      if (paramConfig.type === "integer" || paramConfig.type === "number") {
        parsedValue = value === "" ? undefined : Number(value);
      } else if (paramConfig.type === "boolean") {
        parsedValue = value === "true";
      } else if (paramConfig.type === "array") {
        try {
          parsedValue = JSON.parse(value);
        } catch {
          parsedValue = value;
        }
      }
      onChange(parsedValue);
    }
  };

  return (
    <div className="space-y-1">
      <div className="flex items-center gap-2">
        <span className="font-mono text-xs bg-muted px-2 py-0.5 rounded">
          {paramConfig.type}
        </span>
        <label className="text-sm font-medium">{paramName}</label>
      </div>
      {paramConfig.description && (
        <div className="text-xs text-muted-foreground pl-1">
          {paramConfig.description}
        </div>
      )}
      <Input
        type="text"
        value={displayValue}
        placeholder={paramConfig.default ? `默认值: ${paramConfig.default}` : "输入参数值"}
        className="h-8 text-sm"
        onChange={handleChange}
      />
    </div>
  );
});

ParameterField.displayName = "ParameterField";

// 参数配置面板组件 - 使用 React.memo 优化
interface ParameterPanelProps {
  providerName: string;
  configurableParameters: Array<[string, { type: string; description?: string; default?: unknown }]>;
  currentConfig: Record<string, string | number | boolean | unknown[] | object>;
  onConfigChange: (providerName: string, paramName: string, value: unknown) => void;
}

const ParameterPanel = React.memo<ParameterPanelProps>(({
  providerName,
  configurableParameters,
  currentConfig,
  onConfigChange
}) => {
  const handleParamChange = React.useCallback((paramName: string) => (value: unknown) => {
    onConfigChange(providerName, paramName, value);
  }, [providerName, onConfigChange]);

  return (
    <div className="space-y-3">
      {configurableParameters.map(([paramName, paramConfig]) => (
        <ParameterField
          key={paramName}
          paramName={paramName}
          paramConfig={paramConfig}
          currentValue={currentConfig[paramName] ?? paramConfig.default ?? ""}
          onChange={handleParamChange(paramName)}
        />
      ))}
    </div>
  );
});

ParameterPanel.displayName = "ParameterPanel";

interface ContextProviderSelectorProps {
  // 可用的 providers
  availableProviders: ContextProviderListResponse[];
  // 当前选中的 provider names
  selectedProviderNames?: string[];
  // 当前的 provider 配置
  providerConfigs?: ProviderConfigs;
  // 选择回调
  onSelectionChange: (providerNames: string[], configs: ProviderConfigs) => void;
  // 是否禁用
  disabled?: boolean;
  // 标题
  title?: string;
  // 描述
  description?: string;
}

// 处理参数格式，统一转换为可配置的参数列表
function getConfigurableParameters(
  provider: ContextProviderListResponse
): Array<[string, { type: string; description?: string; default?: unknown }]> {
  const parameters = provider.parameters;

  // 如果是 JSONSchemaParameterDefinition 格式
  if ('properties' in parameters && parameters.properties) {
    return Object.entries(parameters.properties).map(([key, value]) => [
      key,
      {
        type: value.type,
        description: value.description,
        default: value.default,
      },
    ]);
  }

  // 如果是 ContextProviderParameterMap 格式
  return Object.entries(parameters).filter(
    ([paramName]) => !EXCLUDED_CONFIG_PARAMS.includes(paramName)
  );
}

export const ContextProviderSelector: React.FC<ContextProviderSelectorProps> = ({
  availableProviders,
  selectedProviderNames = [],
  providerConfigs = {},
  onSelectionChange,
  disabled = false,
  title = "选择 Context Providers",
  description = "选择用于构建上下文的 providers",
}) => {
  const [dialogOpen, setDialogOpen] = React.useState(false);
  const [internalConfigs, setInternalConfigs] = React.useState<ProviderConfigs>(providerConfigs);

  // 同步外部配置变化
  React.useEffect(() => {
    setInternalConfigs(providerConfigs);
  }, [providerConfigs]);

  // 处理配置变化 - 使用 useCallback 确保引用稳定
  const handleConfigChange = React.useCallback((providerName: string, paramName: string, value: unknown) => {
    setInternalConfigs((prev) => {
      const providerConfig: Record<string, string | number | boolean | unknown[] | object> = { ...(prev[providerName] || {}) };
      if (value === undefined) {
        delete providerConfig[paramName];
      } else {
        providerConfig[paramName] = value as string | number | boolean | unknown[] | object;
      }

      const newConfigs = { ...prev };
      if (Object.keys(providerConfig).length === 0) {
        delete newConfigs[providerName];
      } else {
        newConfigs[providerName] = providerConfig;
      }
      return newConfigs;
    });
  }, []);

  // 将 providers 转换为 SelectionItem 格式
  // 注意：不再依赖 internalConfigs，避免配置变化时重新生成 items
  const providerSelectionItems: SelectionItem[] = React.useMemo(() => {
    return availableProviders.map((provider) => {
      // 获取可配置的参数列表
      const configurableParameters = getConfigurableParameters(provider);
      const paramCount = configurableParameters.length;

      return {
        id: provider.name,
        title: provider.name,
        description: provider.description,
        collapsibleFields: paramCount > 0
          ? [
              {
                key: "parameters",
                label: `参数配置 (${paramCount})`,
                defaultOpen: false,
                // 使用 ParameterPanel 组件，该组件会通过 props 接收 currentConfig
                // 只有 currentConfig 变化时才会重新渲染，不会导致整个 dialog 重新渲染
                content: (
                  <ParameterPanel
                    providerName={provider.name}
                    configurableParameters={configurableParameters}
                    currentConfig={internalConfigs[provider.name] ?? {}}
                    onConfigChange={handleConfigChange}
                  />
                ),
              },
            ]
          : undefined,
      };
    });
  }, [availableProviders, internalConfigs, handleConfigChange]);

  const handleConfirm = (selectedItems: SelectionItem[]) => {
    // 提取选中项目的 ID 并保持顺序
    const newSelectedNames = selectedItems.map(item => item.id);
    onSelectionChange(newSelectedNames, internalConfigs);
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
          {selectedProviderNames.length > 0
            ? `已选择 ${selectedProviderNames.length} 个 Providers`
            : "选择 Context Providers"}
        </Button>
        {selectedProviderNames.length > 0 && (
          <div className="flex flex-wrap gap-2">
            {selectedProviderNames.map((name) => (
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
        items={providerSelectionItems}
        onConfirm={handleConfirm}
        initialSelectedItemIds={selectedProviderNames}
        showSearch={true}
        searchPlaceholder="搜索 providers..."
        listHeight="400px"
      />
    </>
  );
};
