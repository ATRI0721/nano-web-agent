# NanoWebAgent Backend API Documentation

本文档提供了 NanoWebAgent 后端系统的完整 API 接口说明。

## 目录

- [认证与授权](#认证与授权)
- [认证模块 (Auth Module)](#认证模块-auth-module)
- [用户模块 (User Module)](#用户模块-user-module)
- [聊天模块 (Chat Module)](#聊天模块-chat-module)
- [会话模块 (Conversation Module)](#会话模块-conversation-module)
- [Agent 模块 (Agent Module)](#agent-模块-agent-module)
- [技能模块 (Skill Module)](#技能模块-skill-module)
- [工具模块 (Tool Module)](#工具模块-tool-module)
- [上下文构建器模块 (Context Builder Module)](#上下文构建器模块-context-builder-module)
- [上下文提供者模块 (Context Provider Module)](#上下文提供者模块-context-provider-module)
- [文件管理模块 (File Management Module)](#文件管理模块-file-management-module)
- [向量数据库模块 (Vector Database Module)](#向量数据库模块-vector-database-module)

---

## 认证与授权

### 获取 Token

所有需要认证的接口都需要在请求头中包含 JWT Token：

```
Authorization: Bearer <your-jwt-token>
```

Token 可以通过以下方式获取：
- 用户注册 (`POST /user/register`)
- 邮箱验证码登录 (`POST /user/login/code`)
- 密码登录 (`POST /user/login/password`)
- Token 刷新 (`GET /auth/refresh-token`)

---

## 认证模块 (Auth Module)

基础路径：`/auth`

### 1. 发送验证码

**端点：** `POST /auth/send-verification/{type}`

**路径参数：**
- `type` (string) - 验证类型（如 "register"、"reset_password"）

**请求体：**
```json
{
  "email": "user@example.com"
}
```

**响应：**
```json
{
  "message": "Verification code sent"
}
```

**描述：** 向指定邮箱发送验证码，用于注册或密码找回流程。

---

### 2. 验证邮箱验证码

**端点：** `POST /auth/verify-verification`

**请求体：**
```json
{
  "email": "user@example.com",
  "code": "123456"
}
```

**响应：**
```json
{
  "message": "Email verified",
  "valid": true
}
```

**描述：** 验证用户提交的邮箱验证码。

---

### 3. 验证用户身份

**端点：** `GET /auth/verify`

**认证：** 需要 JWT Token

**响应：**
```json
{
  "user": {
    "id": "uuid-string",
    "email": "user@example.com",
    "created_at": "2025-01-01T00:00:00Z",
    "is_active": true
  },
  "access_token": "jwt-token-string"
}
```

**描述：** 验证当前用户的 JWT Token 并返回用户信息和新的访问令牌。

---

### 4. 刷新令牌

**端点：** `GET /auth/refresh-token`

**认证：** 需要 JWT Token

**响应：**
```json
{
  "user": {
    "id": "uuid-string",
    "email": "user@example.com",
    "created_at": "2025-01-01T00:00:00Z",
    "is_active": true
  },
  "access_token": "jwt-token-string"
}
```

**描述：** 刷新用户的访问令牌，返回更新后的用户信息和新令牌。

---

## 用户模块 (User Module)

基础路径：`/user`

### 1. 用户注册

**端点：** `POST /user/register`

**请求体：**
```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

**响应：**
```json
{
  "user": {
    "id": "uuid-string",
    "email": "user@example.com",
    "created_at": "2025-01-01T00:00:00Z",
    "is_active": true
  },
  "access_token": "jwt-token-string"
}
```

**错误响应：**
- `409 Conflict` - 邮箱已被注册

**描述：** 使用邮箱和密码注册新用户。密码至少需要 6 个字符。

---

### 2. 验证码登录

**端点：** `POST /user/login/code`

**请求体：**
```json
{
  "email": "user@example.com",
  "code": "123456"
}
```

**响应：**
```json
{
  "user": {
    "id": "uuid-string",
    "email": "user@example.com",
    "created_at": "2025-01-01T00:00:00Z",
    "is_active": true
  },
  "access_token": "jwt-token-string"
}
```

**错误响应：**
- `404 Not Found` - 用户不存在

**描述：** 使用邮箱和 6 位验证码进行身份验证。

---

### 3. 密码登录

**端点：** `POST /user/login/password`

**请求体：**
```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

**响应：**
```json
{
  "user": {
    "id": "uuid-string",
    "email": "user@example.com",
    "created_at": "2025-01-01T00:00:00Z",
    "is_active": true
  },
  "access_token": "jwt-token-string"
}
```

**错误响应：**
- `404 Not Found` - 用户不存在
- `401 Unauthorized` - 密码错误

**描述：** 使用邮箱和密码进行身份验证。

---

### 4. 删除用户账户

**端点：** `DELETE /user/delete`

**认证：** 需要 JWT Token

**响应：**
```json
{
  "message": "User deleted"
}
```

**描述：** 永久删除已认证用户的账户及所有关联的对话记录。

---

## 聊天模块 (Chat Module)

基础路径：`/chat`

### 聊天补全接口

**端点：** `POST /chat/completions`

**认证：** 需要 JWT Token 和有效的会话

**请求体：**
```json
{
  "message_content": "Hello, how can you help me today?"
}
```

**响应格式：** `text/event-stream` (Server-Sent Events)

**事件流序列：**

1. **Init 事件** - 初始化
```json
{
  "type": "init",
  "conversation_id": "uuid-string",
  "user_message_id": "uuid-string"
}
```

2. **Start 事件** - AI 开始响应
```json
{
  "type": "start",
  "ai_message_id": "uuid-string",
  "conversation_id": "uuid-string"
}
```

3. **Message 事件** - AI 内容块（可多次）
```json
{
  "type": "message",
  "content": "AI生成的文本内容",
  "ai_message_id": "uuid-string",
  "done": false
}
```

4. **Tool Call 事件** - 工具调用请求（可选）
```json
{
  "type": "tool_call",
  "tool_calls": [
    {
      "id": "call_uuid",
      "name": "tool_name",
      "arguments": {
        "param1": "value1"
      }
    }
  ],
  "ai_message_id": "uuid-string",
  "done": false
}
```

5. **Tool Result 事件** - 工具执行结果（可选）
```json
{
  "type": "tool_result",
  "tool_results": [
    {
      "id": "call_uuid",
      "result": "执行结果",
      "success": true
    }
  ],
  "done": false
}
```

6. **Done 事件** - 完成
```json
{
  "type": "done",
  "content": ""
}
```

7. **Error 事件** - 错误
```json
{
  "type": "error",
  "message": "错误描述信息"
}
```

**事件类型汇总：**

| 类型 | 描述 | 出现次数 |
|------|------|----------|
| `init` | 会话初始化 | 开始时一次 |
| `start` | AI 开始生成响应 | 内容前一次 |
| `message` | AI 文本内容块 | 多次，流式 |
| `tool_call` | 工具调用请求 | 可选，多次 |
| `tool_result` | 工具执行结果 | 可选，多次 |
| `done` | 响应完成 | 结束时一次 |
| `error` | 错误信息 | 出错时 |

**描述：** 基于事件总线的流式响应接口。处理用户消息并通过 Server-Sent Events (SSE) 实时推送 AI 响应、工具调用和执行结果。

---

## 会话模块 (Conversation Module)

基础路径：`/conversations`

### 1. 获取会话列表

**端点：** `GET /conversations/`

**认证：** 需要 JWT Token

**响应：**
```json
[
  {
    "id": "uuid-string",
    "title": "Conversation Title",
    "agent_name": "chat",
    "context_builder_name": "default",
    "meta": {
      "key": "value"
    },
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T00:00:00Z"
  }
]
```

**描述：** 获取当前认证用户的所有会话列表。

---

### 2. 获取会话详情

**端点：** `GET /conversations/{conversation_id}`

**认证：** 需要 JWT Token 和会话访问权限

**路径参数：**
- `conversation_id` (string) - 会话 ID

**响应：**
```json
{
  "id": "uuid-string",
  "title": "Conversation Title",
  "agent_name": "chat",
  "context_builder_name": "default",
  "meta": {},
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z",
  "messages": [
    {
      "id": "message-uuid",
      "role": "user",
      "content": "User message content",
      "tool_calls": []
    },
    {
      "id": "message-uuid",
      "role": "assistant",
      "content": "AI response content",
      "tool_calls": [
        {
          "id": "call-uuid",
          "name": "tool_name",
          "arguments": "{\"param\": \"value\"}",
          "status": "completed",
          "tool_result": {
            "id": "result-uuid",
            "content": "Tool execution result"
          }
        }
      ]
    }
  ]
}
```

**描述：** 获取指定会话的详细信息及消息历史记录。

---

### 3. 创建会话

**端点：** `POST /conversations/`

**认证：** 需要 JWT Token

**请求体：**
```json
{
  "conversation": {
    "title": "My New Conversation",
    "agent_name": "chat",
    "context_builder_name": "default",
    "meta": {
      "temperature": 0.7,
      "max_tokens": 2000
    }
  }
}
```

**字段说明：**

| 字段 | 类型 | 必需 | 默认值 | 描述 |
|------|------|------|--------|------|
| `title` | string | 是 | - | 会话标题 |
| `agent_name` | string | 否 | `"chat"` | Agent 名称 |
| `context_builder_name` | string | 否 | `"default"` | 上下文构建器名称 |
| `meta` | object | 否 | `{}` | 对话元数据配置 |

**Agent/Context Builder 名称格式：**
- 内置：直接使用名称，如 `"chat"`、`"default"`
- 自定义：`"user@example.com:name"`

**响应：**
```json
{
  "id": "uuid-string",
  "title": "My New Conversation",
  "agent_name": "chat",
  "context_builder_name": "default",
  "meta": {},
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

---

### 4. 删除会话

**端点：** `DELETE /conversations/{conversation_id}`

**认证：** 需要 JWT Token 和会话访问权限

**路径参数：**
- `conversation_id` (string) - 会话 ID

**响应：**
```json
{
  "detail": "Conversation deleted"
}
```

---

### 5. 更新会话标题

**端点：** `PATCH /conversations/{conversation_id}/title`

**认证：** 需要 JWT Token 和会话访问权限

**路径参数：**
- `conversation_id` (string) - 会话 ID

**请求体：**
```json
{
  "conversation": {
    "title": "Updated Conversation Title"
  }
}
```

**响应：**
```json
{
  "id": "uuid-string",
  "title": "Updated Conversation Title",
  "agent_name": "chat",
  "context_builder_name": "default",
  "meta": {},
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T12:00:00Z"
}
```

---

## Agent 模块 (Agent Module)

基础路径：`/agent`

### 内置 Agent 端点

#### 1. 获取内置 Agent 列表

**端点：** `GET /agent/list`

**认证：** 需要 JWT Token

**响应：**
```json
[
  {
    "name": "chat",
    "description": "General conversation agent",
    "system_prompt": "You are a helpful assistant.",
    "tool_names": ["web_search", "calculator"],
    "skill_names": []
  }
]
```

---

#### 2. 获取内置 Agent 详情

**端点：** `GET /agent/builtin/{agent_name}`

**认证：** 需要 JWT Token

**路径参数：**
- `agent_name` (string) - Agent 名称

**响应：**
```json
{
  "name": "chat",
  "description": "General conversation agent",
  "system_prompt": "You are a helpful assistant.",
  "tool_names": ["web_search", "calculator"],
  "skill_names": []
}
```

---

### 自定义 Agent 端点

#### 3. 获取我的 Agent 列表

**端点：** `GET /agent/my`

**认证：** 需要 JWT Token

**响应：**
```json
[
  {
    "name": "my_assistant",
    "description": "My personal assistant",
    "system_prompt": "You are my personal assistant.",
    "tool_names": ["web_search"],
    "skill_names": []
  }
]
```

---

#### 4. 获取我的 Agent 详情

**端点：** `GET /agent/my/{agent_name}`

**认证：** 需要 JWT Token

**路径参数：**
- `agent_name` (string) - Agent 名称

**响应：**
```json
{
  "name": "my_assistant",
  "description": "My personal assistant",
  "system_prompt": "You are my personal assistant.",
  "tool_names": ["web_search"],
  "skill_names": []
}
```

---

#### 5. 创建自定义 Agent

**端点：** `POST /agent/my`

**认证：** 需要 JWT Token

**请求体：**
```json
{
  "name": "my_assistant",
  "description": "My personal assistant",
  "system_prompt": "You are my personal assistant.",
  "tool_names": ["web_search", "weather"],
  "skill_names": ["time_management"]
}
```

**字段说明：**

| 字段 | 类型 | 必需 | 描述 |
|------|------|------|------|
| `name` | string | 是 | Agent 名称，不能包含冒号 (`:`) |
| `description` | string | 是 | Agent 描述 |
| `system_prompt` | string | 是 | 系统提示词 |
| `tool_names` | array | 否 | 可用工具列表，默认 `[]` |
| `skill_names` | array | 否 | 可用技能列表，默认 `[]` |

**响应：** HTTP 201
```json
{
  "name": "my_assistant",
  "description": "My personal assistant",
  "system_prompt": "You are my personal assistant.",
  "tool_names": ["web_search", "weather"],
  "skill_names": ["time_management"]
}
```

---

#### 6. 更新自定义 Agent

**端点：** `PUT /agent/my/{agent_name}`

**认证：** 需要 JWT Token

**路径参数：**
- `agent_name` (string) - Agent 名称

**请求体：**
```json
{
  "description": "Updated description",
  "system_prompt": "You are an advanced assistant.",
  "tool_names": ["web_search", "calculator"]
}
```

**响应：**
```json
{
  "name": "my_assistant",
  "description": "Updated description",
  "system_prompt": "You are an advanced assistant.",
  "tool_names": ["web_search", "calculator"],
  "skill_names": []
}
```

---

#### 7. 删除自定义 Agent

**端点：** `DELETE /agent/my/{agent_name}`

**认证：** 需要 JWT Token

**路径参数：**
- `agent_name` (string) - Agent 名称

**响应：**
```json
{
  "detail": "Agent 'my_assistant' deleted"
}
```

---

## 技能模块 (Skill Module)

基础路径：`/skill`

> 技能是只读的，系统内置

### 1. 获取技能列表

**端点：** `GET /skill/list`

**认证：** 需要 JWT Token

**响应：**
```json
[
  {
    "name": "academic_research",
    "description": "Skills for academic research",
    "content": "## Academic Research\n\n...",
    "metadata": {
      "category": "research"
    }
  }
]
```

---

### 2. 获取技能详情

**端点：** `GET /skill/{skill_name}`

**认证：** 需要 JWT Token

**路径参数：**
- `skill_name` (string) - 技能名称

**响应：**
```json
{
  "name": "academic_research",
  "description": "Skills for academic research",
  "content": "## Academic Research\n\n...",
  "metadata": {
    "category": "research",
    "difficulty": "advanced"
  }
}
```

---

## 工具模块 (Tool Module)

基础路径：`/tool`

### 1. 获取工具列表

**端点：** `GET /tool/list`

**认证：** 需要 JWT Token

**响应：**
```json
[
  {
    "name": "web_search",
    "description": "Search the web",
    "parameters": {
      "type": "object",
      "properties": {
        "query": {"type": "string"}
      }
    }
  }
]
```

---

### 2. 获取工具详情

**端点：** `GET /tool/{tool_name}`

**认证：** 需要 JWT Token

**路径参数：**
- `tool_name` (string) - 工具名称

**响应：**
```json
{
  "name": "web_search",
  "description": "Search the web",
  "parameters": {
    "type": "object",
    "properties": {
      "query": {"type": "string"}
    }
  }
}
```

**错误响应：**
- `404 Not Found` - 工具不存在

---

## 上下文构建器模块 (Context Builder Module)

基础路径：`/context-builder`

### 1. 获取内置构建器列表

**端点：** `GET /context-builder/list`

**认证：** 需要 JWT Token

**响应：**
```json
[
  {
    "name": "default",
    "description": "Default context builder",
    "provider_names": ["history", "sliding_window"],
    "provider_configs": {}
  }
]
```

---

### 2. 获取内置构建器详情

**端点：** `GET /context-builder/builtin/{builder_name}`

**认证：** 需要 JWT Token

**路径参数：**
- `builder_name` (string) - 构建器名称

**响应：**
```json
{
  "name": "default",
  "description": "Default context builder",
  "provider_names": ["history", "sliding_window"],
  "provider_configs": {}
}
```

---

### 3. 获取我的构建器列表

**端点：** `GET /context-builder/my`

**认证：** 需要 JWT Token

**响应：**
```json
[
  {
    "name": "my_builder",
    "description": "My custom builder",
    "provider_names": ["history"],
    "provider_configs": {}
  }
]
```

---

### 4. 获取我的构建器详情

**端点：** `GET /context-builder/my/{builder_name}`

**认证：** 需要 JWT Token

**路径参数：**
- `builder_name` (string) - 构建器名称

---

### 5. 创建上下文构建器

**端点：** `POST /context-builder/my`

**认证：** 需要 JWT Token

**请求体：**
```json
{
  "name": "my_builder",
  "description": "My custom builder",
  "provider_names": ["history", "rag"],
  "provider_configs": {
    "rag": {
      "collection_name": "my_knowledge_base"
    }
  }
}
```

**字段说明：**

| 字段 | 类型 | 必需 | 描述 |
|------|------|------|------|
| `name` | string | 是 | 名称，不能包含冒号 (`:`) |
| `description` | string | 是 | 描述 |
| `provider_names` | array | 否 | 提供者名称列表 |
| `provider_configs` | object | 否 | 提供者配置 |

**响应：** HTTP 201

---

### 6. 更新上下文构建器

**端点：** `PUT /context-builder/my/{builder_name}`

**认证：** 需要 JWT Token

**路径参数：**
- `builder_name` (string) - 构建器名称

**请求体：**
```json
{
  "description": "Updated description",
  "provider_names": ["history", "memory"],
  "provider_configs": {}
}
```

---

### 7. 删除上下文构建器

**端点：** `DELETE /context-builder/my/{builder_name}`

**认证：** 需要 JWT Token

**路径参数：**
- `builder_name` (string) - 构建器名称

**响应：**
```json
{
  "detail": "Context builder 'my_builder' deleted"
}
```

---

## 上下文提供者模块 (Context Provider Module)

基础路径：`/context-provider`

> 上下文提供者是只读的，系统内置

### 1. 获取提供者列表

**端点：** `GET /context-provider/list`

**认证：** 需要 JWT Token

**响应：**
```json
[
  {
    "name": "history",
    "description": "Conversation history provider",
    "parameters": {
      "max_messages": {"type": "integer"}
    }
  }
]
```

---

### 2. 获取提供者详情

**端点：** `GET /context-provider/{provider_name}`

**认证：** 需要 JWT Token

**路径参数：**
- `provider_name` (string) - 提供者名称

**响应：**
```json
{
  "name": "history",
  "description": "Conversation history provider",
  "parameters": {
    "max_messages": {"type": "integer"}
  }
}
```

**错误响应：**
- `400 Bad Request` - 提供者名称包含冒号
- `404 Not Found` - 提供者不存在

---

## 文件管理模块 (File Management Module)

基础路径：`/files`

### 1. 获取文件上传配置

**端点：** `GET /files/config`

**认证：** 需要 JWT Token

**响应：**
```json
{
  "allowed_content_types": [
    "image/jpeg",
    "image/png",
    "application/pdf",
    "text/plain"
  ],
  "max_file_size": 52428800,
  "max_file_size_mb": 50.0
}
```

**描述：** 获取系统允许的文件类型和大小限制配置。

---

### 2. 上传文件

**端点：** `POST /files/upload`

**认证：** 需要 JWT Token

**请求体：** multipart/form-data
- `file`: 文件对象（必需）

**支持的文件类型：**
- 图片：JPEG, PNG, GIF, WebP
- 文档：PDF, TXT, Markdown, JSON, CSV

**最大文件大小：** 50MB

**响应：** HTTP 201
```json
{
  "file_id": "string",
  "filename": "string",
  "file_size": 0,
  "content_type": "string",
  "upload_time": "2024-01-01T00:00:00Z"
}
```

**错误响应：**
- `400 Bad Request` - 文件名无效、类型不支持或大小超限
- `500 Internal Server Error` - 服务器错误

---

### 3. 获取文件列表

**端点：** `GET /files/`

**认证：** 需要 JWT Token

**响应：**
```json
{
  "files": [
    {
      "file_id": "string",
      "filename": "string",
      "file_size": 0,
      "content_type": "string",
      "upload_time": "2024-01-01T00:00:00Z"
    }
  ],
  "total": 0
}
```

---

### 4. 下载文件

**端点：** `GET /files/{file_id}`

**认证：** 需要 JWT Token

**路径参数：**
- `file_id` (string) - 文件 ID

**响应：** 文件流 (StreamingResponse)

**响应头：**
- `Content-Disposition: attachment; filename="{filename}"`
- `Content-Length`: 文件大小
- `Content-Type`: 文件的 MIME 类型

---

### 5. 删除文件

**端点：** `DELETE /files/{file_id}`

**认证：** 需要 JWT Token

**路径参数：**
- `file_id` (string) - 文件 ID

**响应：**
```json
{
  "detail": "File deleted successfully"
}
```

---

### 6. 获取文件信息

**端点：** `GET /files/{file_id}/info`

**认证：** 需要 JWT Token

**路径参数：**
- `file_id` (string) - 文件 ID

**响应：**
```json
{
  "file_id": "string",
  "filename": "string",
  "file_size": 0,
  "content_type": "string",
  "upload_time": "2024-01-01T00:00:00Z"
}
```

---

## 向量数据库模块 (Vector Database Module)

基础路径：`/vector-db`

### 1. 创建集合

**端点：** `POST /vector-db/collections`

**认证：** 需要 JWT Token

**请求体：**
```json
{
  "collection_name": "string"
}
```

**响应：** HTTP 201
```json
{
  "success": true,
  "message": "Collection 'xxx' created successfully"
}
```

---

### 2. 删除集合

**端点：** `DELETE /vector-db/collections`

**认证：** 需要 JWT Token

**请求体：**
```json
{
  "collection_name": "string"
}
```

**响应：**
```json
{
  "success": true,
  "message": "Collection 'xxx' deleted successfully"
}
```

**警告：** 此操作不可逆，将删除集合及所有文档。

---

### 3. 列出集合

**端点：** `GET /vector-db/collections`

**认证：** 需要 JWT Token

**响应：**
```json
{
  "collections": ["collection1", "collection2"]
}
```

---

### 4. 统计文档数量

**端点：** `GET /vector-db/collections/{collection_name}/count`

**认证：** 需要 JWT Token

**路径参数：**
- `collection_name` (string) - 集合名称

**响应：**
```json
{
  "collection_name": "string",
  "count": 0
}
```

---

### 5. 添加文档

**端点：** `POST /vector-db/documents`

**认证：** 需要 JWT Token

**请求体（方式 1 - 使用已上传文件）：**
```json
{
  "collection_name": "my_knowledge_base",
  "file_ids": ["file_id_1", "file_id_2"]
}
```

**请求体（方式 2 - 直接提供文本）：**
```json
{
  "collection_name": "my_knowledge_base",
  "texts": ["文档内容 1", "文档内容 2"],
  "metadatas": [{"key": "value"}],
  "ids": ["id1", "id2"]
}
```

**字段说明：**

| 字段 | 类型 | 必需 | 描述 |
|------|------|------|------|
| `collection_name` | string | 是 | 集合名称 |
| `file_ids` | array | 否* | 文件 ID 列表 |
| `texts` | array | 否* | 文本内容列表 |
| `metadatas` | array | 否 | 元数据列表 |
| `ids` | array | 否 | 文档 ID 列表 |

*注：`file_ids` 和 `texts` 二选一

**文件编码处理：**
- 优先 UTF-8 解码
- 失败后尝试 GBK、GB2312、Big5
- 全部失败时使用 UTF-8 with replacement

**响应：** HTTP 201
```json
{
  "document_ids": ["id1", "id2"]
}
```

---

### 6. 删除文档

**端点：** `DELETE /vector-db/documents`

**认证：** 需要 JWT Token

**请求体：**
```json
{
  "collection_name": "string",
  "document_ids": ["id1", "id2"]
}
```

**响应：**
```json
{
  "deleted_count": 2
}
```

---

### 7. 获取单个文档

**端点：** `GET /vector-db/documents/{document_id}`

**认证：** 需要 JWT Token

**路径参数：**
- `document_id` (string) - 文档 ID

**查询参数：**
- `collection_name` (string, 必需) - 集合名称

**响应：**
```json
{
  "id": "string",
  "text": "string",
  "metadata": {}
}
```

---

### 8. 向量相似度搜索

**端点：** `POST /vector-db/search`

**认证：** 需要 JWT Token

**请求体：**
```json
{
  "collection_name": "string",
  "query": "string",
  "n_results": 10,
  "where": {"key": "value"}
}
```

**字段说明：**

| 字段 | 类型 | 必需 | 默认值 | 描述 |
|------|------|------|--------|------|
| `collection_name` | string | 是 | - | 集合名称 |
| `query` | string | 是 | - | 查询文本 |
| `n_results` | integer | 否 | 10 | 返回结果数 (1-100) |
| `where` | object | 否 | - | 元数据过滤条件 |

**响应：**
```json
{
  "results": [
    {
      "id": "string",
      "text": "string",
      "metadata": {},
      "score": 0.95
    }
  ],
  "total": 10
}
```

**字段说明：**
- `score`: 相似度得分（0-1，越高越相似）

---

## 通用说明

### 认证

所有 API 端点都需要用户认证。在请求头中包含 JWT Token：

```
Authorization: Bearer <your-jwt-token>
```

### 错误响应格式

所有错误响应遵循标准格式：

```json
{
  "detail": "错误描述信息"
}
```

### HTTP 状态码

| 状态码 | 描述 |
|--------|------|
| `200 OK` | 请求成功 |
| `201 Created` | 资源创建成功 |
| `400 Bad Request` | 请求参数无效 |
| `401 Unauthorized` | 未认证或 Token 无效 |
| `403 Forbidden` | 无权限访问资源 |
| `404 Not Found` | 资源不存在 |
| `409 Conflict` | 资源冲突（如重复创建） |
| `422 Unprocessable Entity` | 验证错误 |
| `500 Internal Server Error` | 服务器内部错误 |

### 数据格式

- 所有请求和响应使用 JSON 格式（文件上传/下载除外）
- 所有时间字段遵循 ISO 8601 格式（如 `2024-01-01T00:00:00Z`）
- 所有 ID 为 UUID 字符串格式

### 命名约定

#### 内置资源 vs 自定义资源

系统内置资源和用户自定义资源使用不同的命名格式：

**内置资源：** 直接使用名称
- Agent: `"chat"`, `"research"`
- Context Builder: `"default"`, `"rag"`
- Context Provider: `"history"`, `"memory"`

**自定义资源：** 使用 `用户邮箱:资源名称` 格式
- Agent: `"user@example.com:my_agent"`
- Context Builder: `"user@example.com:my_builder"`

---

## 附录

### 数据模型参考

#### UserResponse
```json
{
  "id": "uuid-string",
  "email": "user@example.com",
  "created_at": "2025-01-01T00:00:00Z",
  "is_active": true
}
```

#### ConversationResponse
```json
{
  "id": "uuid-string",
  "title": "string",
  "agent_name": "string",
  "context_builder_name": "string",
  "meta": {},
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

#### MessageBase
```json
{
  "id": "uuid-string",
  "role": "user|assistant|system",
  "content": "string",
  "tool_calls": []
}
```

#### ToolCallBase
```json
{
  "id": "string",
  "name": "string",
  "arguments": "string",
  "status": "string",
  "tool_result": {}
}
```

#### AgentResponse
```json
{
  "name": "string",
  "description": "string",
  "system_prompt": "string",
  "tool_names": ["string"],
  "skill_names": ["string"]
}
```

#### SkillResponse
```json
{
  "name": "string",
  "description": "string",
  "content": "string",
  "metadata": {}
}
```

#### ToolResponse
```json
{
  "name": "string",
  "description": "string",
  "parameters": {}
}
```

#### ContextBuilderResponse
```json
{
  "name": "string",
  "description": "string",
  "provider_names": ["string"],
  "provider_configs": {}
}
```

#### ContextProviderResponse
```json
{
  "name": "string",
  "description": "string",
  "parameters": {}
}
```

---

## 更新日志

- 2026-03-04: 初始版本，包含所有模块的 API 文档
