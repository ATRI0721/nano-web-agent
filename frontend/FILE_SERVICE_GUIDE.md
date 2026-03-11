# 文件服务使用指南

本文档介绍如何使用前端文件管理功能。

## 目录结构

```
src/
├── types/
│   └── file.ts          # 文件相关类型定义
├── apis/
│   └── file.ts          # 文件 API 接口
├── stores/
│   └── fileStore.ts     # 文件状态管理
└── services/
    └── fileService.ts   # 文件业务逻辑服务
```

## 功能特性

### API 接口
- ✅ 获取上传配置 (`getFileUploadConfig`)
- ✅ 上传文件 (`uploadFile`)
- ✅ 获取文件列表 (`getFileList`)
- ✅ 下载文件 (`downloadFile`)
- ✅ 获取文件信息 (`getFileInfo`)
- ✅ 删除文件 (`deleteFile`)

### Store 状态管理
- ✅ 文件列表缓存
- ✅ 上传配置缓存
- ✅ 文件增删改查
- ✅ 按内容类型筛选

### Service 服务
- ✅ 封装业务逻辑
- ✅ 自动同步状态到 Store
- ✅ 下载文件自动处理
- ✅ 初始化加载方法

## 使用示例

### 1. 基础使用

```typescript
import { fileService } from '@/services';
import { useFileStore } from '@/stores';

// 组件中使用
function MyComponent() {
  const { files, uploadConfig } = useFileStore();

  // 加载文件列表
  useEffect(() => {
    fileService.fetchFileList();
  }, []);

  return (
    <div>
      <h2>我的文件 ({files.length})</h2>
      {files.map(file => (
        <div key={file.file_id}>
          <p>{file.filename}</p>
          <p>{file.file_size} bytes</p>
        </div>
      ))}
    </div>
  );
}
```

### 2. 上传文件

```typescript
import { fileService } from '@/services';

async function handleFileUpload(event: ChangeEvent<HTMLInputElement>) {
  const file = event.target.files?.[0];
  if (!file) return;

  try {
    const uploadedFile = await fileService.uploadFile(file);
    console.log('上传成功:', uploadedFile);
  } catch (error) {
    console.error('上传失败:', error);
  }
}
```

### 3. 下载文件

```typescript
import { fileService } from '@/services';

async function handleDownload(fileId: string) {
  try {
    await fileService.downloadFile(fileId);
    // 文件会自动下载到浏览器默认下载位置
  } catch (error) {
    console.error('下载失败:', error);
  }
}
```

### 4. 删除文件

```typescript
import { fileService } from '@/services';

async function handleDelete(fileId: string) {
  if (!confirm('确定要删除这个文件吗？')) return;

  try {
    await fileService.deleteFile(fileId);
    console.log('删除成功');
  } catch (error) {
    console.error('删除失败:', error);
  }
}
```

### 5. 获取上传配置

```typescript
import { fileService } from '@/services';

async function loadUploadConfig() {
  const config = await fileService.fetchUploadConfig();
  console.log('允许的文件类型:', config.allowed_content_types);
  console.log('最大文件大小:', config.max_file_size_mb, 'MB');
}
```

### 6. 初始化加载

```typescript
import { fileService } from '@/services';

// 应用启动时初始化
async function initializeApp() {
  await fileService.initialize();
  // 会同时加载上传配置和文件列表
}
```

## 高级用法

### 文件类型验证

```typescript
import { fileService } from '@/services';

async function validateAndUpload(file: File) {
  const config = fileService.getUploadConfig();

  if (!config) {
    await fileService.fetchUploadConfig();
  }

  const uploadConfig = fileService.getUploadConfig()!;

  // 检查文件类型
  if (!uploadConfig.allowed_content_types.includes(file.type)) {
    alert(`不支持的文件类型: ${file.type}`);
    return;
  }

  // 检查文件大小
  if (file.size > uploadConfig.max_file_size) {
    alert(`文件过大，最大允许 ${uploadConfig.max_file_size_mb} MB`);
    return;
  }

  // 上传文件
  await fileService.uploadFile(file);
}
```

### 按类型筛选文件

```typescript
import { fileService } from '@/services';

// 获取所有图片文件
const imageFiles = fileService.findFilesByContentType('image/jpeg');

// 或从 Store 中获取
const { getFilesByContentType } = useFileStore.getState();
const pdfFiles = getFilesByContentType('application/pdf');
```

### 批量操作

```typescript
import { fileService } from '@/services';

async function deleteMultipleFiles(fileIds: string[]) {
  for (const fileId of fileIds) {
    try {
      await fileService.deleteFile(fileId);
    } catch (error) {
      console.error(`删除文件 ${fileId} 失败:`, error);
    }
  }
}
```

## 类型定义

```typescript
// 文件元数据
interface FileMetadata {
  file_id: string;
  filename: string;
  file_size: number;
  content_type: string;
  upload_time: string;
}

// 上传配置
interface FileUploadConfig {
  allowed_content_types: string[];
  max_file_size: number;
  max_file_size_mb: number;
}
```

## 注意事项

1. **文件大小限制**: 默认最大 50MB
2. **支持的文件类型**:
   - 图片: JPEG, PNG, GIF, WebP
   - 文档: PDF, TXT, Markdown, JSON, CSV
3. **权限**: 所有操作都需要用户登录
4. **下载**: 下载功能会自动处理文件名和类型
5. **状态同步**: Service 层会自动同步数据到 Store

## API 端点映射

| Service 方法 | API 端点 | 说明 |
|------------|---------|------|
| `fetchUploadConfig()` | `GET /files/config` | 获取上传配置 |
| `uploadFile()` | `POST /files/upload` | 上传文件 |
| `fetchFileList()` | `GET /files/` | 获取文件列表 |
| `downloadFile()` | `GET /files/{file_id}` | 下载文件 |
| `fetchFileInfo()` | `GET /files/{file_id}/info` | 获取文件信息 |
| `deleteFile()` | `DELETE /files/{file_id}` | 删除文件 |
