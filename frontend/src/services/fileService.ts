import {
  getFileUploadConfig,
  uploadFile,
  getFileList,
  downloadFile,
  getFileInfo,
  deleteFile,
} from '@/apis/file';
import type {
  FileUploadResponse,
  FileUploadConfig,
} from '@/types/file';
import { useFileStore } from '@/stores/fileStore';

/**
 * 文件服务
 * 封装文件相关的 API 调用和业务逻辑
 */
export const fileService = {
  /**
   * 获取文件上传配置
   */
  async fetchUploadConfig(): Promise<FileUploadConfig> {
    const config = await getFileUploadConfig();
    useFileStore.getState().setUploadConfig(config);
    return config;
  },

  /**
   * 上传文件
   */
  async uploadFile(file: File): Promise<FileUploadResponse> {
    const uploadedFile = await uploadFile(file);

    // 添加到 store
    useFileStore.getState().addFile(uploadedFile);

    return uploadedFile;
  },

  /**
   * 获取文件列表
   */
  async fetchFileList(): Promise<FileUploadResponse[]> {
    const response = await getFileList();

    // 更新 store
    useFileStore.getState().setFiles(response.files);
    useFileStore.getState().setTotal(response.total);

    return response.files;
  },

  /**
   * 下载文件
   */
  async downloadFile(fileId: string, filename?: string): Promise<void> {
    const blob = await downloadFile(fileId);

    // 创建下载链接
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;

    // 使用服务器返回的文件名或传入的文件名
    const file = useFileStore.getState().getFileById(fileId);
    link.download = filename || file?.filename || 'download';

    // 触发下载
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);

    // 清理对象 URL
    window.URL.revokeObjectURL(url);
  },

  /**
   * 获取文件信息
   */
  async fetchFileInfo(fileId: string): Promise<FileUploadResponse> {
    const fileInfo = await getFileInfo(fileId);

    // 更新 store 中的文件信息
    useFileStore.getState().updateFile(fileId, fileInfo);

    return fileInfo;
  },

  /**
   * 删除文件
   */
  async deleteFile(fileId: string): Promise<void> {
    await deleteFile(fileId);

    // 从 store 中移除
    useFileStore.getState().removeFile(fileId);
  },

  /**
   * 根据ID查找文件
   */
  findFileById(fileId: string): FileUploadResponse | undefined {
    return useFileStore.getState().getFileById(fileId);
  },

  /**
   * 根据内容类型查找文件
   */
  findFilesByContentType(contentType: string): FileUploadResponse[] {
    return useFileStore.getState().getFilesByContentType(contentType);
  },

  /**
   * 获取所有文件
   */
  getAllFiles(): FileUploadResponse[] {
    return useFileStore.getState().files;
  },

  /**
   * 获取文件总数
   */
  getTotalFiles(): number {
    return useFileStore.getState().total;
  },

  /**
   * 获取上传配置
   */
  getUploadConfig(): FileUploadConfig | null {
    return useFileStore.getState().uploadConfig;
  },

  /**
   * 清空文件数据
   */
  clearFiles(): void {
    useFileStore.getState().clearFiles();
  },

  /**
   * 清空上传配置
   */
  clearUploadConfig(): void {
    useFileStore.getState().clearUploadConfig();
  },

  /**
   * 清空所有数据
   */
  clearAll(): void {
    useFileStore.getState().clearAll();
  },

  /**
   * 初始化：加载上传配置和文件列表
   */
  async initialize(): Promise<void> {
    await Promise.all([
      this.fetchUploadConfig(),
      this.fetchFileList(),
    ]);
  },
};
