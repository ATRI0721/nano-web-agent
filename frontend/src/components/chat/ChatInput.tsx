import { useState, useRef, useEffect } from "react";
import { useConversationStore } from "@/stores/conversationStore";
import { useUIStore } from "@/stores/uiStore";
import { chatService } from "@/services/chatService";
import { conversationService } from "@/services/conversationService";
import { fileService } from "@/services/fileService";
import { Textarea } from "@/components/ui/textarea";
import { Button } from "@/components/ui/button";
import { FileBrowserContent } from "@/components/chat/file/FileBrowserContent";
import { Paperclip, Send, X } from "lucide-react";
import type { FileUploadResponse } from "@/types/file";

const ChatInput = () => {
  const [input, setInput] = useState("");
  const [attachments, setAttachments] = useState<string[]>([]);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const { currentConversationId } = useConversationStore();
  const { getConversationLoading, setGlobalLoading, isGlobalLoading, selectedAgent, selectedContextBuilder, pushDialog } = useUIStore();

  // 从 uiStore 获取当前会话的 loading 状态
  const isLoading = currentConversationId
    ? getConversationLoading(currentConversationId)
    : false;

  // 自动调整 textarea 高度
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
      textareaRef.current.style.height =
        Math.min(textareaRef.current.scrollHeight, 120) + "px";
    }
  }, [input]);

  // 处理附件按钮点击 - 打开文件浏览器
  const handleAttachmentClick = () => {
    pushDialog({
      context: (
        <FileBrowserContent
          onFileSelect={handleFileSelect}
          multiSelect={true}
          initialSelectedFiles={attachments}
        />
      ),
    });
  };

  // 处理文件选择
  const handleFileSelect = (files: FileUploadResponse | FileUploadResponse[]) => {
    const filesArray = Array.isArray(files) ? files : [files];

    // 限制最多3个附件
    const remainingSlots = 3 - attachments.length;
    const filesToAdd = filesArray.slice(0, remainingSlots);

    // 添加文件ID到附件列表
    const newFileIds = filesToAdd.map((f) => f.file_id);
    setAttachments((prev) => [...prev, ...newFileIds]);
  };

  // 移除附件
  const handleRemoveAttachment = (fileId: string) => {
    setAttachments((prev) => prev.filter((id) => id !== fileId));
  };

  // 发送消息
  const handleSend = async () => {
    if ((!input.trim() && attachments.length === 0) || isLoading || isGlobalLoading) return;

    const messageContent = input.trim();
    setInput("");
    const currentAttachments = [...attachments];
    setAttachments([]);

    try {
      let conversationId = currentConversationId;

      // 如果没有当前对话，先创建一个
      if (!conversationId) {
        setGlobalLoading(true);

        // 从 uiStore 获取选择的 agent 和 context_builder，如果没有则使用默认值
        const agentName = selectedAgent || "chat";
        const contextBuilderName = selectedContextBuilder || "default";

        // 创建新对话
        const newConversation = await conversationService.createConversation({
          conversation: {
            title: messageContent.slice(0, 20) || "File Attachment", // 使用消息的前20个字符作为标题
            agent_name: agentName,
            context_builder_name: contextBuilderName,
          },
        });

        conversationId = newConversation.id;
        setGlobalLoading(false);
      }

      // 发送消息
      await chatService.sendMessage(
        conversationId,
        messageContent,
        currentAttachments.length > 0 ? { attachments: currentAttachments } : {}
      );

    } catch (error) {
      console.error("Failed to send message:", error);
      setGlobalLoading(false);
      // 如果发送失败，恢复附件列表
      setAttachments(currentAttachments);
    }
  };

  // 处理键盘事件
  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault(); // 阻止默认的换行行为
      handleSend();
    }
  };

  return (
    <div className="max-w-4xl mx-auto w-full p-1">
      {/* Attachments Preview - 在输入框上方显示 */}
      {attachments.length > 0 && (
        <div className="mb-2 flex flex-wrap gap-2">
          {attachments.map((fileId) => {
            const file = fileService.findFileById(fileId);
            return (
              <div
                key={fileId}
                className="flex items-center gap-2 px-3 py-2 bg-white rounded-lg text-sm border border-gray-200 shadow-sm"
              >
                <Paperclip className="h-4 w-4 text-gray-500" />
                <span className="text-gray-700 truncate max-w-[150px]">
                  {file?.filename || fileId}
                </span>
                <Button
                  variant="ghost"
                  size="icon"
                  className="h-5 w-5 hover:bg-gray-100"
                  onClick={() => handleRemoveAttachment(fileId)}
                >
                  <X className="h-3 w-3" />
                </Button>
              </div>
            );
          })}
        </div>
      )}

      {/* Input Container */}
      <div className="relative flex flex-col gap-2 rounded-3xl p-3 border border-gray-200 shadow-md focus-within:ring-2 focus-within:ring-primary-500 transition-all">
        {/* Text Input */}
        <div className="min-w-0">
          <Textarea
            ref={textareaRef}
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="输入消息..."
            rows={1}
            className="w-full bg-transparent resize-none border-none outline-none shadow-none text-gray-800 placeholder-gray-400 text-base leading-relaxed focus-visible:ring-0 focus-visible:shadow-none p-0"
            style={{ maxHeight: "120px" }}
          />
        </div>

        {/* Bottom Row - Attachment and Send */}
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            {/* Attachment Button */}
            <Button
              variant="ghost"
              size="icon"
              className="h-8 w-8 text-gray-500 hover:text-gray-700"
              onClick={handleAttachmentClick}
              disabled={attachments.length >= 3}
              title={attachments.length >= 3 ? "最多支持3个附件" : "选择附件"}
            >
              <Paperclip className="h-4 w-4" />
            </Button>
          </div>

          <Button
            onClick={handleSend}
            disabled={(!input.trim() && attachments.length === 0) || isLoading || isGlobalLoading}
            size="icon"
            className="h-8 w-8 rounded-lg"
          >
            <Send className="h-4 w-4" />
          </Button>
        </div>
      </div>
    </div>
  );
};

export default ChatInput;
