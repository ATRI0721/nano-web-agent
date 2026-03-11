import api from './api';
import type {
  FileUploadResponse,
  FileListResponse,
  FileDeleteResponse,
  FileUploadConfig,
} from '@/types/file';

/**
 * 文件模块 API
 */

/**
 * 获取文件上传配置
 */
export const getFileUploadConfig = async (): Promise<FileUploadConfig> => {
  const response = await api.get<FileUploadConfig>('/files/config');
  return response.data;
};

/**
 * 上传文件
 */
export const uploadFile = async (
  file: File
): Promise<FileUploadResponse> => {
  const formData = new FormData();
  formData.append('file', file);

  const response = await api.post<FileUploadResponse>('/files/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
  return response.data;
};

/**
 * 获取文件列表
 */
export const getFileList = async (): Promise<FileListResponse> => {
  const response = await api.get<FileListResponse>('/files/');
  return response.data;
};

/**
 * 下载文件
 */
export const downloadFile = async (fileId: string): Promise<Blob> => {
  const response = await api.get<Blob>(`/files/${fileId}`, {
    responseType: 'blob',
  });
  return response.data;
};

/**
 * 获取文件信息
 */
export const getFileInfo = async (fileId: string): Promise<FileUploadResponse> => {
  const response = await api.get<FileUploadResponse>(`/files/${fileId}/info`);
  return response.data;
};

/**
 * 删除文件
 */
export const deleteFile = async (fileId: string): Promise<FileDeleteResponse> => {
  const response = await api.delete<FileDeleteResponse>(`/files/${fileId}`);
  return response.data;
};
