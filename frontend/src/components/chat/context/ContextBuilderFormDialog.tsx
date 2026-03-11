import * as React from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import * as z from "zod";
import {
  DialogHeader,
  DialogTitle,
  DialogDescription,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import {
  Form,
  FormControl,
  FormDescription,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from "@/components/ui/form";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { contextBuilderService } from "@/services/contextBuilderService";
import { useContextProviderStore } from "@/stores/contextProviderStore";
import type {
  CreateContextBuilderRequest,
  ProviderConfigs,
} from "@/types/context";
import { ContextProviderSelector } from "./ContextProviderSelector";

// 表单验证模式
const contextBuilderFormSchema = z.object({
  name: z.string().min(1, "Context Builder name is required"),
  description: z.string().min(1, "Description is required"),
});

type ContextBuilderFormValues = z.infer<typeof contextBuilderFormSchema>;

interface ContextBuilderFormContentProps {
  // Dialog 标题
  title?: string;
  // Dialog 描述
  description?: string;
  // 提交按钮文字
  submitButtonText?: string;
  // 初始值（用于编辑模式）
  initialValues?: Partial<CreateContextBuilderRequest & { name: string }>;
  // 禁用的字段（用于编辑时禁止修改某些字段）
  disabledFields?: Array<'name' | 'description' | 'provider_names' | 'provider_configs'>;
  // 自定义提交函数
  onSubmit?: (data: CreateContextBuilderRequest) => Promise<void>;
  // 成功回调
  onSuccess?: () => void;
  // 取消回调
  onCancel?: () => void;
}

const ContextBuilderFormContent: React.FC<ContextBuilderFormContentProps> = ({
  title = "Create Custom Context Builder",
  description = "Create a custom context builder with specific providers",
  submitButtonText = "Create Context Builder",
  initialValues,
  disabledFields = [],
  onSubmit,
  onSuccess,
  onCancel,
}) => {
  const [loading, setLoading] = React.useState(false);
  const [error, setError] = React.useState<string | null>(null);
  const [selectedProviderNames, setSelectedProviderNames] = React.useState<string[]>(
    initialValues?.provider_names || []
  );
  const [providerConfigs, setProviderConfigs] = React.useState<ProviderConfigs>(
    initialValues?.provider_configs || {}
  );

  // 从 store 获取可用的 providers
  const availableProviders = useContextProviderStore((state) => state.contextProviders);

  // 初始化表单
  const form = useForm<ContextBuilderFormValues>({
    resolver: zodResolver(contextBuilderFormSchema),
    defaultValues: {
      name: initialValues?.name || "",
      description: initialValues?.description || "",
    },
  });

  // 当 initialValues 变化时更新表单
  React.useEffect(() => {
    if (initialValues) {
      form.reset({
        name: initialValues.name || "",
        description: initialValues.description || "",
      });
      setSelectedProviderNames(initialValues.provider_names || []);
      setProviderConfigs(initialValues.provider_configs || {});
    }
  }, [initialValues, form]);

  const handleProviderSelectionChange = (names: string[], configs: ProviderConfigs) => {
    setSelectedProviderNames(names);
    setProviderConfigs(configs);
  };

  const handleSubmit = async (values: ContextBuilderFormValues) => {
    setError(null);
    setLoading(true);

    try {
      const data: CreateContextBuilderRequest = {
        ...values,
        provider_names: selectedProviderNames,
        provider_configs: providerConfigs,
      };

      // 使用自定义提交函数或默认的创建函数
      if (onSubmit) {
        await onSubmit(data);
      } else {
        await contextBuilderService.createContextBuilder(data);
      }

      // 重置表单（如果没有提供初始值）
      if (!initialValues) {
        form.reset();
        setSelectedProviderNames([]);
        setProviderConfigs({});
      }
      onSuccess?.();
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Failed to save context builder");
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <DialogHeader>
        <DialogTitle>{title}</DialogTitle>
        <DialogDescription>{description}</DialogDescription>
      </DialogHeader>

      <Form {...form}>
        <form
          onSubmit={form.handleSubmit(handleSubmit)}
          className="space-y-4 mt-4"
        >
          {/* Name */}
          <FormField
            control={form.control}
            name="name"
            render={({ field }) => (
              <FormItem>
                <FormLabel>Name</FormLabel>
                <FormControl>
                  <Input
                    placeholder="e.g., My Context Builder"
                    disabled={loading || disabledFields.includes("name")}
                    {...field}
                  />
                </FormControl>
                <FormMessage />
              </FormItem>
            )}
          />

          {/* Description */}
          <FormField
            control={form.control}
            name="description"
            render={({ field }) => (
              <FormItem>
                <FormLabel>Description</FormLabel>
                <FormControl>
                  <Textarea
                    placeholder="Describe what this context builder does..."
                    disabled={loading || disabledFields.includes("description")}
                    rows={3}
                    {...field}
                  />
                </FormControl>
                <FormMessage />
              </FormItem>
            )}
          />

          {/* Provider Selection */}
          <FormField
            control={form.control}
            name="name"
            render={() => (
              <FormItem>
                <FormLabel>Context Providers</FormLabel>
                <FormDescription>
                  选择用于构建上下文的 providers
                </FormDescription>
                <FormControl>
                  <ContextProviderSelector
                    availableProviders={availableProviders}
                    selectedProviderNames={selectedProviderNames}
                    providerConfigs={providerConfigs}
                    onSelectionChange={handleProviderSelectionChange}
                    disabled={
                      loading || disabledFields.includes("provider_names")
                    }
                  />
                </FormControl>
                <FormMessage />
              </FormItem>
            )}
          />

          {/* Error Message */}
          {error && (
            <div className="text-sm text-destructive bg-destructive/10 p-3 rounded-md">
              {error}
            </div>
          )}

          {/* Actions */}
          <div className="flex justify-end gap-2 pt-4">
            {/* 如果所有字段都被禁用（只读模式），只显示关闭按钮 */}
            {disabledFields.length >= 4 ? (
              <Button
                type="button"
                variant="outline"
                onClick={onCancel}
                disabled={loading}
              >
                Close
              </Button>
            ) : (
              <>
                <Button
                  type="button"
                  variant="outline"
                  onClick={onCancel}
                  disabled={loading}
                >
                  Cancel
                </Button>
                <Button type="submit" disabled={loading}>
                  {loading ? "Saving..." : submitButtonText}
                </Button>
              </>
            )}
          </div>
        </form>
      </Form>
    </>
  );
};

export default ContextBuilderFormContent;
