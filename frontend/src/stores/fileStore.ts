import { create } from 'zustand';
import type { FileUploadResponse, FileUploadConfig } from '@/types/file';

interface FileState {
  // 状态
  files: FileUploadResponse[];
  uploadConfig: FileUploadConfig | null;
  total: number;

  // 数据操作 - 纯同步操作
  setFiles: (files: FileUploadResponse[]) => void;
  addFile: (file: FileUploadResponse) => void;
  removeFile: (fileId: string) => void;
  updateFile: (fileId: string, file: FileUploadResponse) => void;
  setUploadConfig: (config: FileUploadConfig) => void;
  setTotal: (total: number) => void;

  // 查询方法
  getFileById: (fileId: string) => FileUploadResponse | undefined;
  getFilesByContentType: (contentType: string) => FileUploadResponse[];

  // 清空数据
  clearFiles: () => void;
  clearUploadConfig: () => void;
  clearAll: () => void;
}

export const useFileStore = create<FileState>((set, get) => ({
  // 初始状态
  files: [],
  uploadConfig: null,
  total: 0,

  // 数据操作
  setFiles: (files) => set({ files }),

  setTotal: (total) => set({ total }),

  setUploadConfig: (config) => set({ uploadConfig: config }),

  addFile: (file) =>
    set((state) => ({
      files: [file, ...state.files],
      total: state.total + 1,
    })),

  removeFile: (fileId) =>
    set((state) => ({
      files: state.files.filter((f) => f.file_id !== fileId),
      total: Math.max(0, state.total - 1),
    })),

  updateFile: (fileId, file) =>
    set((state) => ({
      files: state.files.map((f) =>
        f.file_id === fileId ? file : f
      ),
    })),

  // 查询方法
  getFileById: (fileId) => {
    const { files } = get();
    return files.find((f) => f.file_id === fileId);
  },

  getFilesByContentType: (contentType) => {
    const { files } = get();
    return files.filter((f) => f.content_type === contentType);
  },

  // 清空数据
  clearFiles: () => set({ files: [], total: 0 }),
  clearUploadConfig: () => set({ uploadConfig: null }),
  clearAll: () => set({ files: [], uploadConfig: null, total: 0 }),
}));
