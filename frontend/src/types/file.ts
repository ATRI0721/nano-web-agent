/**
 * 文件管理相关类型定义
 */

/**
 * 文件元数据
 */
export interface FileMetadata {
  file_id: string;
  filename: string;
  file_size: number;
  content_type: string;
  upload_time: string;
}

/**
 * 文件上传响应
 */
export interface FileUploadResponse {
  file_id: string;
  filename: string;
  file_size: number;
  content_type: string;
  upload_time: string;
}

/**
 * 文件列表响应
 */
export interface FileListResponse {
  files: FileUploadResponse[];
  total: number;
}

/**
 * 文件删除响应
 */
export interface FileDeleteResponse {
  detail: string;
}

/**
 * 文件上传配置
 */
export interface FileUploadConfig {
  allowed_content_types: string[];
  max_file_size: number;
  max_file_size_mb: number;
}

/**
 * 文件上传请求参数
 */
export interface FileUploadRequest {
  file: File;
}
