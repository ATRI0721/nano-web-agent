import { useState } from 'react';
import { FileText, Download, Trash2, Upload, FileImage, FileVideo, FileAudio, FileArchive, File, Search } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { fileService } from '@/services/fileService';
import { useUIStore } from '@/stores/uiStore';
import { useFileStore } from '@/stores/fileStore';
import type { FileUploadResponse } from '@/types/file';

/**
 * 获取文件图标
 */
const getFileIcon = (contentType: string) => {
  if (contentType.startsWith('image/')) return <FileImage className="h-5 w-5 text-blue-500" />;
  if (contentType.startsWith('video/')) return <FileVideo className="h-5 w-5 text-purple-500" />;
  if (contentType.startsWith('audio/')) return <FileAudio className="h-5 w-5 text-green-500" />;
  if (contentType.includes('zip') || contentType.includes('rar') || contentType.includes('tar')) return <FileArchive className="h-5 w-5 text-yellow-500" />;
  if (contentType.startsWith('text/') || contentType.includes('pdf') || contentType.includes('document')) return <FileText className="h-5 w-5 text-red-500" />;
  return <File className="h-5 w-5 text-gray-500" />;
};

/**
 * 格式化文件大小
 */
const formatFileSize = (bytes: number): string => {
  if (bytes === 0) return '0 B';
  const k = 1024;
  const sizes = ['B', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return `${parseFloat((bytes / Math.pow(k, i)).toFixed(2))} ${sizes[i]}`;
};

/**
 * 格式化日期时间
 */
const formatDateTime = (dateString: string): string => {
  const date = new Date(dateString);
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  });
};

interface FileBrowserContentProps {
  onFileSelect?: (file: FileUploadResponse) => void;
  multiSelect?: boolean;
  initialSelectedFiles?: string[]; // 已选择的文件ID列表
}

/**
 * 文件浏览对话框内容组件
 */
export const FileBrowserContent = ({ onFileSelect, multiSelect = false, initialSelectedFiles = [] }: FileBrowserContentProps) => {
  const { popDialog } = useUIStore();
  const { files, removeFile } = useFileStore();
  const [uploading, setUploading] = useState(false);
  const [selectedFiles, setSelectedFiles] = useState<Set<string>>(new Set(initialSelectedFiles));
  const [error, setError] = useState<string | null>(null);
  const [searchQuery, setSearchQuery] = useState('');

  // 根据搜索关键词过滤文件列表
  const filteredFiles = files.filter(file =>
    file.filename.toLowerCase().includes(searchQuery.toLowerCase())
  );

  // 处理文件上传
  const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    try {
      setUploading(true);
      setError(null);
      // fileService.uploadFile 内部已经调用了 addFile，不需要再次调用
      await fileService.uploadFile(file);
    } catch (err) {
      console.error('上传文件失败:', err);
      setError('上传文件失败，请稍后重试');
    } finally {
      setUploading(false);
      // 清空 input，允许重复上传同一文件
      event.target.value = '';
    }
  };

  // 处理文件下载
  const handleFileDownload = async (file: FileUploadResponse) => {
    try {
      await fileService.downloadFile(file.file_id, file.filename);
    } catch (err) {
      console.error('下载文件失败:', err);
      setError('下载文件失败，请稍后重试');
    }
  };

  // 处理文件删除
  const handleFileDelete = async (fileId: string, filename: string) => {
    if (!confirm(`确定要删除文件 "${filename}" 吗？`)) return;

    try {
      setError(null);
      await fileService.deleteFile(fileId);
      // 使用 store 方法移除文件
      removeFile(fileId);
      // 从选中状态中移除
      setSelectedFiles(prev => {
        const newSet = new Set(prev);
        newSet.delete(fileId);
        return newSet;
      });
    } catch (err) {
      console.error('删除文件失败:', err);
      setError('删除文件失败，请稍后重试');
    }
  };

  // 处理文件选择
  const handleFileSelect = (file: FileUploadResponse) => {
    if (multiSelect) {
      setSelectedFiles(prev => {
        const newSet = new Set(prev);
        if (newSet.has(file.file_id)) {
          newSet.delete(file.file_id);
        } else {
          newSet.add(file.file_id);
        }
        return newSet;
      });
    } else {
      if (onFileSelect) {
        onFileSelect(file);
        // 单选模式下选择文件后关闭对话框
        popDialog();
      }
    }
  };

  // 确认选择（多选模式）
  const handleConfirmSelection = () => {
    if (onFileSelect && multiSelect && selectedFiles.size > 0) {
      const selected = files.filter(f => selectedFiles.has(f.file_id));
      // 触发回调，传递选中的文件数组
      (onFileSelect as any)(selected);
      // 关闭对话框
      popDialog();
    }
  };

  return (
    <div className="flex flex-col h-[600px]">
      {/* 搜索和操作按钮栏 */}
      <div className="flex items-center justify-between mb-4 gap-4">
        {/* 搜索框 */}
        <div className="flex-1 max-w-md">
          <div className="relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-muted-foreground" />
            <Input
              type="text"
              placeholder="搜索文件名..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="pl-9"
            />
          </div>
        </div>

        {/* 操作按钮 */}
        <div className="flex items-center gap-2">
          {/* 多选模式下的确认按钮 */}
          {multiSelect && selectedFiles.size > 0 && (
            <Button onClick={handleConfirmSelection} size="sm">
              确认选择 ({selectedFiles.size})
            </Button>
          )}
          {/* 上传按钮 */}
          <Button
            variant="default"
            size="sm"
            disabled={uploading}
            asChild
          >
            <label className="cursor-pointer">
              <Upload className="h-4 w-4 mr-1" />
              {uploading ? '上传中...' : '上传文件'}
              <input
                type="file"
                className="hidden"
                onChange={handleFileUpload}
                disabled={uploading}
              />
            </label>
          </Button>
        </div>
      </div>

      {/* 错误提示 */}
      {error && (
        <div className="mb-4 p-3 bg-destructive/10 border border-destructive/20 rounded-md text-sm text-destructive">
          {error}
        </div>
      )}

      {/* 文件列表 */}
      <div className="flex-1 overflow-y-auto rounded-md">
        {filteredFiles.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full text-muted-foreground">
            <File className="h-12 w-12 mb-2 opacity-50" />
            <p>{searchQuery ? '未找到匹配的文件' : '暂无文件'}</p>
            <p className="text-sm mt-1">{searchQuery ? '请尝试其他搜索关键词' : '点击"上传文件"按钮开始上传'}</p>
          </div>
        ) : (
          <div className="space-y-2 p-2">
            {filteredFiles.map((file) => (
              <div
                key={file.file_id}
                className={`flex items-center gap-3 p-3 rounded-lg hover:bg-accent/50 transition-colors border ${
                  selectedFiles.has(file.file_id) ? 'bg-accent border-accent' : 'border-border'
                }`}
              >
                {/* 选择框（多选模式） */}
                {multiSelect && (
                  <input
                    type="checkbox"
                    checked={selectedFiles.has(file.file_id)}
                    onChange={() => handleFileSelect(file)}
                    className="h-4 w-4"
                  />
                )}

                {/* 文件图标 */}
                <div className="flex-shrink-0">
                  {getFileIcon(file.content_type)}
                </div>

                {/* 文件信息 */}
                <div
                  className="flex-1 min-w-0"
                  onClick={() => !multiSelect && handleFileSelect(file)}
                >
                  <div className="font-medium truncate cursor-pointer" title={file.filename}>
                    {file.filename}
                  </div>
                  <div className="text-xs text-muted-foreground flex gap-2">
                    <span>{formatFileSize(file.file_size)}</span>
                    <span>•</span>
                    <span>{file.content_type}</span>
                    <span>•</span>
                    <span>{formatDateTime(file.upload_time)}</span>
                  </div>
                </div>

                {/* 操作按钮 */}
                <div className="flex items-center gap-1">
                  <Button
                    variant="ghost"
                    size="icon"
                    className="h-8 w-8"
                    onClick={() => handleFileDownload(file)}
                    title="下载"
                  >
                    <Download className="h-4 w-4" />
                  </Button>
                  <Button
                    variant="ghost"
                    size="icon"
                    className="h-8 w-8 text-destructive hover:text-destructive"
                    onClick={() => handleFileDelete(file.file_id, file.filename)}
                    title="删除"
                  >
                    <Trash2 className="h-4 w-4" />
                  </Button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* 底部统计信息 */}
      <div className="mt-4 text-sm text-muted-foreground flex justify-between">
        <span>
          {searchQuery ? `找到 ${filteredFiles.length} 个文件` : `共 ${files.length} 个文件`}
          {searchQuery && filteredFiles.length !== files.length && ` (总共 ${files.length} 个)`}
        </span>
        {multiSelect && selectedFiles.size > 0 && (
          <span>已选择 {selectedFiles.size} 个文件</span>
        )}
      </div>
    </div>
  );
};
