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
import { agentService } from "@/services/agentService";
import { useToolStore } from "@/stores/toolStore";
import { useSkillStore } from "@/stores/skillStore";
import { ToolSelector } from "./ToolSelector";
import { SkillSelector } from "./SkillSelector";
import type { CreateAgentRequest } from "@/types/agent";

// 表单验证模式
const agentFormSchema = z.object({
  name: z.string().min(1, "Agent name is required"),
  description: z.string().min(1, "Description is required"),
  system_prompt: z.string().min(1, "System prompt is required"),
  tool_names: z.array(z.string()).optional(),
  skill_names: z.array(z.string()).optional(),
});

type AgentFormValues = z.infer<typeof agentFormSchema>;

interface AgentFormContentProps {
  // Dialog 标题
  title?: string;
  // Dialog 描述
  description?: string;
  // 提交按钮文字
  submitButtonText?: string;
  // 初始值（用于编辑模式）
  initialValues?: Partial<CreateAgentRequest & { name: string }>;
  // 禁用的字段（用于编辑时禁止修改某些字段）
  disabledFields?: Array<'name' | 'description' | 'system_prompt' | 'tool_names' | 'skill_names'>;
  // 自定义提交函数
  onSubmit?: (data: CreateAgentRequest) => Promise<void>;
  // 成功回调
  onSuccess?: () => void;
  // 取消回调
  onCancel?: () => void;
}

const AgentFormContent: React.FC<AgentFormContentProps> = ({
  title = "Create Custom Agent",
  description = "Create a custom AI agent with specific capabilities and behaviors",
  submitButtonText = "Create Agent",
  initialValues,
  disabledFields = [],
  onSubmit,
  onSuccess,
  onCancel,
}) => {
  const [loading, setLoading] = React.useState(false);
  const [error, setError] = React.useState<string | null>(null);
  const [selectedToolNames, setSelectedToolNames] = React.useState<string[]>(
    initialValues?.tool_names || []
  );
  const [selectedSkillNames, setSelectedSkillNames] = React.useState<string[]>(
    initialValues?.skill_names || []
  );

  // 从 store 获取可用的 tools 和 skills
  const availableTools = useToolStore((state) => state.tools);
  const availableSkills = useSkillStore((state) => state.skills);

  // 初始化表单
  const form = useForm<AgentFormValues>({
    resolver: zodResolver(agentFormSchema),
    defaultValues: {
      name: initialValues?.name || "",
      description: initialValues?.description || "",
      system_prompt: initialValues?.system_prompt || "",
      tool_names: initialValues?.tool_names ?? [],
      skill_names: initialValues?.skill_names ?? [],
    },
  });

  // 当 initialValues 变化时更新表单
  React.useEffect(() => {
    if (initialValues) {
      form.reset({
        name: initialValues.name || "",
        description: initialValues.description || "",
        system_prompt: initialValues.system_prompt || "",
        tool_names: initialValues.tool_names || [],
        skill_names: initialValues.skill_names || [],
      });
      setSelectedToolNames(initialValues.tool_names || []);
      setSelectedSkillNames(initialValues.skill_names || []);
    }
  }, [initialValues, form]);

  const handleSubmit = async (values: AgentFormValues) => {
    setError(null);
    setLoading(true);

    try {
      const data: CreateAgentRequest = {
        name: values.name,
        description: values.description,
        system_prompt: values.system_prompt,
        tool_names: selectedToolNames,
        skill_names: selectedSkillNames,
      };

      // 使用自定义提交函数或默认的创建函数
      if (onSubmit) {
        await onSubmit(data);
      } else {
        await agentService.createCustomAgent(data);
      }

      // 重置表单（如果没有提供初始值）
      if (!initialValues) {
        form.reset();
        setSelectedToolNames([]);
        setSelectedSkillNames([]);
      }
      onSuccess?.();
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Failed to save agent");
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
                    placeholder="e.g., Code Reviewer"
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
                    placeholder="Describe what this agent does..."
                    disabled={loading || disabledFields.includes("description")}
                    rows={2}
                    {...field}
                  />
                </FormControl>
                <FormMessage />
              </FormItem>
            )}
          />

          {/* System Prompt */}
          <FormField
            control={form.control}
            name="system_prompt"
            render={({ field }) => (
              <FormItem>
                <FormLabel>System Prompt</FormLabel>
                <FormControl>
                  <Textarea
                    placeholder="Define the agent's behavior and instructions..."
                    disabled={
                      loading || disabledFields.includes("system_prompt")
                    }
                    rows={6}
                    {...field}
                  />
                </FormControl>
                <FormMessage />
              </FormItem>
            )}
          />

          {/* Tools Selection */}
          <FormField
            control={form.control}
            name="tool_names"
            render={() => (
              <FormItem>
                <FormLabel>Tools</FormLabel>
                <FormDescription>选择 Agent 可以使用的工具</FormDescription>
                <FormControl>
                  <ToolSelector
                    availableTools={availableTools}
                    selectedToolNames={selectedToolNames}
                    onSelectionChange={setSelectedToolNames}
                    disabled={loading || disabledFields.includes("tool_names")}
                  />
                </FormControl>
                <FormMessage />
              </FormItem>
            )}
          />

          {/* Skills Selection */}
          <FormField
            control={form.control}
            name="skill_names"
            render={() => (
              <FormItem>
                <FormLabel>Skills</FormLabel>
                <FormDescription>选择 Agent 可以使用的技能</FormDescription>
                <FormControl>
                  <SkillSelector
                    availableSkills={availableSkills}
                    selectedSkillNames={selectedSkillNames}
                    onSelectionChange={setSelectedSkillNames}
                    disabled={loading || disabledFields.includes("skill_names")}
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
            {disabledFields.length >= 5 ? (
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

export default AgentFormContent;
