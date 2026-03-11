import { useEffect, useState, useCallback } from 'react';
import { Database, Plus, Trash2, FileText, AlertCircle, Upload } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { vectorDbService } from '@/services/vectorDbService';
import { useVectorDbStore } from '@/stores/vectorDbStore';
import { useUIStore } from '@/stores/uiStore';
import { FileBrowserContent } from '@/components/chat/file/FileBrowserContent';
import { showSuccess, showError, showInfo } from '@/utils/tip';
import type { FileUploadResponse } from '@/types/file';

interface VectorDbBrowserContentProps {
  onCollectionSelect?: (collectionName: string) => void;
  multiSelect?: boolean;
  initialSelectedCollections?: string[];
}

/**
 * 向量数据库浏览对话框内容组件
 */
export const VectorDbBrowserContent = ({
  onCollectionSelect,
  multiSelect = false,
  initialSelectedCollections = []
}: VectorDbBrowserContentProps) => {
  const { popDialog, pushDialog } = useUIStore();
  const collections = useVectorDbStore((state) => state.collections);
  const collectionCounts = useVectorDbStore((state) => state.collectionCounts);

  const [loading, setLoading] = useState(true);
  const [creating, setCreating] = useState(false);
  const [deleting, setDeleting] = useState<string | null>(null);
  const [addingFile, setAddingFile] = useState<string | null>(null);
  const [selectedCollections, setSelectedCollections] = useState<Set<string>>(
    new Set(initialSelectedCollections)
  );
  const [error, setError] = useState<string | null>(null);
  const [newCollectionName, setNewCollectionName] = useState('');

  // 加载集合列表
  const loadCollections = useCallback(async () => {
    try {
      setLoading(true);
      setError(null);
      await vectorDbService.fetchCollections();
      await vectorDbService.fetchAllCollectionCounts();
    } catch (err) {
      console.error('加载集合列表失败:', err);
      setError('加载集合列表失败，请稍后重试');
    } finally {
      setLoading(false);
    }
  }, []);

  // 组件挂载时加载集合列表
  useEffect(() => {
    loadCollections();
  }, [loadCollections]);

  // 处理创建集合
  const handleCreateCollection = async () => {
    if (!newCollectionName.trim()) {
      showError('请输入集合名称');
      return;
    }

    if (collections.includes(newCollectionName.trim())) {
      showError('集合已存在');
      return;
    }

    try {
      setCreating(true);
      setError(null);
      showInfo(`正在创建集合 "${newCollectionName.trim()}"...`);

      await vectorDbService.createCollection({
        collection_name: newCollectionName.trim(),
      });

      showSuccess(`集合 "${newCollectionName.trim()}" 创建成功`);
      setNewCollectionName('');
    } catch (err) {
      console.error('创建集合失败:', err);
      showError('创建集合失败，请稍后重试');
      setError('创建集合失败，请稍后重试');
    } finally {
      setCreating(false);
    }
  };

  // 处理删除集合
  const handleDeleteCollection = async (collectionName: string) => {
    if (!confirm(`确定要删除集合 "${collectionName}" 吗？此操作不可恢复。`)) {
      return;
    }

    try {
      setDeleting(collectionName);
      setError(null);
      showInfo(`正在删除集合 "${collectionName}"...`);

      await vectorDbService.deleteCollection({
        collection_name: collectionName,
      });

      showSuccess(`集合 "${collectionName}" 删除成功`);

      // 从选中状态中移除
      setSelectedCollections((prev) => {
        const newSet = new Set(prev);
        newSet.delete(collectionName);
        return newSet;
      });
    } catch (err) {
      console.error('删除集合失败:', err);
      showError('删除集合失败，请稍后重试');
      setError('删除集合失败，请稍后重试');
    } finally {
      setDeleting(null);
    }
  };

  // 处理集合选择
  const handleCollectionSelect = (collectionName: string) => {
    if (multiSelect) {
      setSelectedCollections((prev) => {
        const newSet = new Set(prev);
        if (newSet.has(collectionName)) {
          newSet.delete(collectionName);
        } else {
          newSet.add(collectionName);
        }
        return newSet;
      });
    } else {
      if (onCollectionSelect) {
        onCollectionSelect(collectionName);
        // 单选模式下选择集合后关闭对话框
        popDialog();
      }
    }
  };

  // 确认选择（多选模式）
  const handleConfirmSelection = () => {
    if (onCollectionSelect && multiSelect && selectedCollections.size > 0) {
      // 触发回调，传递选中的集合名称数组
      (onCollectionSelect as any)(Array.from(selectedCollections));
      // 关闭对话框
      popDialog();
    }
  };

  // 处理回车键创建集合
  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      handleCreateCollection();
    }
  };

  // 处理添加文档到集合
  const handleAddDocument = (collectionName: string) => {
    // 打开文件浏览器对话框
    pushDialog({
      title: '选择要添加的文件',
      context: (
        <FileBrowserContent
          onFileSelect={(fileOrFiles: FileUploadResponse | FileUploadResponse[]) => {
            if (Array.isArray(fileOrFiles)) {
              // 多选文件
              fileOrFiles.forEach(file => handleFileSelectedForCollection(collectionName, file));
            } else {
              // 单选文件
              handleFileSelectedForCollection(collectionName, fileOrFiles);
            }
          }}
          multiSelect={true}
        />
      ),
    });
  };

  // 处理文件选择后添加到集合
  const handleFileSelectedForCollection = async (collectionName: string, file: FileUploadResponse) => {
    try {
      setAddingFile(collectionName);
      setError(null);

      // 显示处理中的提示
      showInfo(`正在处理文件 "${file.filename}" 并添加到集合 "${collectionName}"...`);

      // 添加文件到集合（使用分块）
      const result = await vectorDbService.addFileWithChunkingSimple(collectionName, file.file_id);

      // 显示成功提示
      showSuccess(
        `文件 "${file.filename}" 已成功添加到集合 "${collectionName}" (${result.total_chunks} 个分块)`
      );

      // 重新加载集合计数
      await vectorDbService.fetchCollectionCount(collectionName);
    } catch (err) {
      console.error('添加文件到集合失败:', err);
      const errorMessage = `添加文件 "${file.filename}" 到集合 "${collectionName}" 失败: ${err instanceof Error ? err.message : '未知错误'}`;
      showError(errorMessage);
      setError(errorMessage);
    } finally {
      setAddingFile(null);
    }
  };

  return (
    <div className="flex flex-col h-[600px]">
      {/* 操作按钮栏 */}
      <div className="flex items-center justify-end mb-4 gap-2">
        {/* 多选模式下的确认按钮 */}
        {multiSelect && selectedCollections.size > 0 && (
          <Button onClick={handleConfirmSelection} size="sm">
            确认选择 ({selectedCollections.size})
          </Button>
        )}
      </div>

      {/* 创建集合输入框 */}
      <div className="mb-4">
        <div className="flex gap-2">
          <Input
            type="text"
            placeholder="输入新集合名称..."
            value={newCollectionName}
            onChange={(e) => setNewCollectionName(e.target.value)}
            onKeyPress={handleKeyPress}
            disabled={creating}
          />
          <Button
            onClick={handleCreateCollection}
            disabled={creating || !newCollectionName.trim()}
            size="sm"
          >
            <Plus className="h-4 w-4 mr-1" />
            {creating ? '创建中...' : '创建'}
          </Button>
        </div>
      </div>

      {/* 错误提示 */}
      {error && (
        <div className="mb-4 p-3 bg-destructive/10 border border-destructive/20 rounded-md text-sm text-destructive flex items-center gap-2">
          <AlertCircle className="h-4 w-4 flex-shrink-0" />
          {error}
        </div>
      )}

      {/* 集合列表 */}
      <div className="flex-1 overflow-y-auto rounded-md">
        {loading ? (
          <div className="flex items-center justify-center h-full text-muted-foreground">
            加载中...
          </div>
        ) : collections.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full text-muted-foreground">
            <Database className="h-12 w-12 mb-2 opacity-50" />
            <p>暂无集合</p>
            <p className="text-sm mt-1">输入集合名称并点击"创建"按钮开始</p>
          </div>
        ) : (
          <div className="space-y-2 p-2">
            {collections.map((collectionName) => {
              const count = collectionCounts[collectionName] || 0;
              const isSelected = selectedCollections.has(collectionName);
              const isDeleting = deleting === collectionName;

              return (
                <div
                  key={collectionName}
                  className={`flex items-center gap-3 p-3 rounded-lg hover:bg-accent/50 transition-colors border ${
                    isSelected ? 'bg-accent border-accent' : 'border-border'
                  }`}
                >
                  {/* 选择框（多选模式） */}
                  {multiSelect && (
                    <input
                      type="checkbox"
                      checked={isSelected}
                      onChange={() => handleCollectionSelect(collectionName)}
                      className="h-4 w-4"
                    />
                  )}

                  {/* 数据库图标 */}
                  <div className="flex-shrink-0">
                    <Database
                      className={`h-5 w-5 ${
                        count > 0 ? 'text-blue-500' : 'text-gray-400'
                      }`}
                    />
                  </div>

                  {/* 集合信息 */}
                  <div
                    className="flex-1 min-w-0 cursor-pointer"
                    onClick={() => !multiSelect && handleCollectionSelect(collectionName)}
                  >
                    <div className="font-medium truncate" title={collectionName}>
                      {collectionName}
                    </div>
                    <div className="text-xs text-muted-foreground flex gap-2">
                      <span className="flex items-center gap-1">
                        <FileText className="h-3 w-3" />
                        {count} 个文档
                      </span>
                    </div>
                  </div>

                  {/* 操作按钮 */}
                  <div className="flex items-center gap-1">
                    <Button
                      variant="ghost"
                      size="icon"
                      className="h-8 w-8"
                      onClick={() => handleAddDocument(collectionName)}
                      disabled={addingFile === collectionName}
                      title="添加文档"
                    >
                      <Upload className="h-4 w-4" />
                    </Button>
                    <Button
                      variant="ghost"
                      size="icon"
                      className="h-8 w-8 text-destructive hover:text-destructive"
                      onClick={() => handleDeleteCollection(collectionName)}
                      disabled={isDeleting}
                      title="删除"
                    >
                      <Trash2 className="h-4 w-4" />
                    </Button>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>

      {/* 底部统计信息 */}
      <div className="mt-4 text-sm text-muted-foreground flex justify-between">
        <span>共 {collections.length} 个集合</span>
        {multiSelect && selectedCollections.size > 0 && (
          <span>已选择 {selectedCollections.size} 个集合</span>
        )}
      </div>
    </div>
  );
};
