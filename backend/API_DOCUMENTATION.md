# NanoWebAgent Backend API 接口文档

## 概述

NanoWebAgent Backend 是一个基于 FastAPI 的 AI 对话服务后端，提供用户认证、对话管理、Agent 管理、工具调用、上下文提供者等功能。

### 基础信息

- **框架**: FastAPI
- **认证方式**: JWT Bearer Token
- **响应格式**: JSON
- **流式响应**: Server-Sent Events (SSE)
- **端口**: 8000
- **前缀**: `/api/v1`

### 认证

除认证相关接口外，所有接口都需要在请求头中携带 JWT Token：

```
Authorization: Bearer <access_token>
```

---

## API 模块

### 1. 认证模块 (Auth)

#### 1.1 发送验证码

发送注册或重置密码的验证码到用户邮箱。

**接口**: `POST /auth/send-verification/{type}`

**路径参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| type | string | 是 | 验证码类型（注册/重置密码） |

**请求体**:
```json
{
  "email": "user@example.com"
}
```

**响应**:
```json
{
  "message": "Verification code sent"
}
```

---

#### 1.2 验证邮箱验证码

验证用户输入的邮箱验证码是否正确。

**接口**: `POST /auth/verify-verification`

**请求体**:
```json
{
  "email": "user@example.com",
  "code": "123456"
}
```

**字段说明**:
| 字段 | 类型 | 必填 | 约束 | 说明 |
|------|------|------|------|------|
| email | string | 是 | 有效邮箱 | 邮箱地址 |
| code | string | 是 | 长度6位 | 验证码 |

**响应**:
```json
{
  "message": "Email verified",
  "valid": true
}
```

---

#### 1.3 验证用户身份

验证当前用户的身份并返回用户信息和 token。

**接口**: `GET /auth/verify`

**请求头**: 需要认证

**响应**:
```json
{
  "user": {
    "id": "string",
    "email": "user@example.com",
    "created_at": "2024-01-01T00:00:00Z",
    "is_active": true
  },
  "access_token": "string"
}
```

---

#### 1.4 刷新 Token

刷新用户的访问令牌。

**接口**: `GET /auth/refresh-token`

**请求头**: 需要认证

**响应**:
```json
{
  "user": {
    "id": "string",
    "email": "user@example.com",
    "created_at": "2024-01-01T00:00:00Z",
    "is_active": true
  },
  "access_token": "string"
}
```

---

### 2. 用户模块 (User)

#### 2.1 用户注册

创建新用户账号。

**接口**: `POST /user/register`

**请求体**:
```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

**字段说明**:
| 字段 | 类型 | 必填 | 约束 | 说明 |
|------|------|------|------|------|
| email | string | 是 | 有效邮箱 | 邮箱地址 |
| password | string | 是 | 最小6位 | 密码 |

**响应** (201):
```json
{
  "user": {
    "id": "string",
    "email": "user@example.com",
    "created_at": "2024-01-01T00:00:00Z",
    "is_active": true
  },
  "access_token": "string"
}
```

**错误响应** (400):
```json
{
  "detail": "User already exists"
}
```

---

#### 2.2 验证码登录

使用邮箱和验证码登录。

**接口**: `POST /user/login/code`

**请求体**:
```json
{
  "email": "user@example.com",
  "code": "123456"
}
```

**字段说明**:
| 字段 | 类型 | 必填 | 约束 | 说明 |
|------|------|------|------|------|
| email | string | 是 | 有效邮箱 | 邮箱地址 |
| code | string | 是 | 长度6位 | 验证码 |

**响应**:
```json
{
  "user": {
    "id": "string",
    "email": "user@example.com",
    "created_at": "2024-01-01T00:00:00Z",
    "is_active": true
  },
  "access_token": "string"
}
```

**错误响应** (400):
```json
{
  "detail": "User not found"
}
```

---

#### 2.3 密码登录

使用邮箱和密码登录。

**接口**: `POST /user/login/password`

**请求体**:
```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

**响应**:
```json
{
  "user": {
    "id": "string",
    "email": "user@example.com",
    "created_at": "2024-01-01T00:00:00Z",
    "is_active": true
  },
  "access_token": "string"
}
```

**错误响应** (400):
- `User not found` - 用户不存在
- `Invalid password` - 密码错误

---

#### 2.4 删除用户

删除当前用户账号。

**接口**: `DELETE /user/delete`

**请求头**: 需要认证

**响应**:
```json
{
  "message": "User deleted"
}
```

---

### 3. 聊天模块 (Chat)

#### 3.1 聊天补全 (流式)

基于 Redis Stream 的流式聊天 API，支持 Server-Sent Events (SSE) 格式响应。

**接口**: `POST /chat/completions`

**请求头**: 需要认证

**路径参数** (通过依赖注入):
| 参数 | 类型 | 说明 |
|------|------|------|
| conversation_id | string | 会话 ID (从 URL 获取) |

**请求体**:
```json
{
  "message_content": "你好，请介绍一下你自己"
}
```

**SSE 响应事件类型**:

| 事件类型 | 说明 | 数据结构 |
|---------|------|---------|
| init | 初始化事件 | `{"type": "init", "conversation_id": "...", "user_message_id": "..."}` |
| start | AI 开始响应 | `{"type": "start", "ai_message_id": "...", "conversation_id": "...", "done": false}` |
| message | 内容块 | `{"type": "message", "content": "...", "done": false}` |
| tool_call | 工具调用 | `{"type": "tool_call", "tool_calls": [...], "done": false}` |
| tool_result | 工具结果 | `{"type": "tool_result", "tool_results": [...], "done": false}` |
| done | 完成事件 | `{"type": "done", "content": ""}` |
| error | 错误事件 | `{"type": "error", "message": "..."}` |

**tool_call 数据结构**:
```json
{
  "tool_calls": [
    {
      "id": "call_xxx",
      "name": "tool_name",
      "arguments": {...}
    }
  ]
}
```

**tool_result 数据结构**:
```json
{
  "tool_results": [
    {
      "id": "call_xxx",
      "name": "tool_name",
      "result": "执行结果",
      "success": true,
      "error": null
    }
  ]
}
```

**响应头**:
```
Content-Type: text/event-stream
Cache-Control: no-cache
Connection: keep-alive
X-Accel-Buffering: no
```

---

### 4. 会话模块 (Conversation)

#### 4.1 获取会话列表

获取当前用户的所有会话列表。

**接口**: `GET /conversations/`

**请求头**: 需要认证

**响应** (200):
```json
[
  {
    "id": "string",
    "title": "对话标题",
    "agent_name": "chat",
    "context_builder_name": "default",
    "meta": {},
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T00:00:00Z"
  }
]
```

---

#### 4.2 获取会话详情

获取指定会话的详情及消息历史。

**接口**: `GET /conversations/{conversation_id}`

**请求头**: 需要认证

**路径参数**:
| 参数 | 类型 | 说明 |
|------|------|------|
| conversation_id | string | 会话 ID |

**响应** (200):
```json
{
  "id": "string",
  "title": "对话标题",
  "agent_name": "chat",
  "context_builder_name": "default",
  "meta": {},
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z",
  "messages": [
    {
      "id": "string",
      "role": "user",
      "content": "用户消息",
      "tool_calls": []
    },
    {
      "id": "string",
      "role": "assistant",
      "content": "AI 回复",
      "tool_calls": [
        {
          "id": "call_xxx",
          "name": "tool_name",
          "arguments": "{}",
          "status": "completed",
          "tool_result": {
            "id": "string",
            "content": "结果"
          }
        }
      ]
    }
  ]
}
```

---

#### 4.3 创建会话

创建新的对话会话。

**接口**: `POST /conversations/`

**请求头**: 需要认证

**请求体**:
```json
{
  "conversation": {
    "title": "新对话",
    "agent_name": "chat",
    "context_builder_name": "default",
    "meta": {}
  }
}
```

**字段说明**:
| 字段 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| title | string | 是 | - | 会话标题 |
| agent_name | string | 是 | "chat" | Agent 名称，支持内置或自定义 (格式: `user@example.com:agent_name`) |
| context_builder_name | string | 是 | "default" | Context Builder 名称，支持内置或自定义 |
| meta | dict | 否 | {} | 对话元数据，主要为 context_provider 的参数配置 |

**响应** (200):
```json
{
  "id": "string",
  "title": "新对话",
  "agent_name": "chat",
  "context_builder_name": "default",
  "meta": {},
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

**错误响应**:
- 404: Agent 或 Context Builder 不存在
- 403: 自定义资源不属于当前用户

---

#### 4.4 删除会话

删除指定的对话会话。

**接口**: `DELETE /conversations/{conversation_id}`

**请求头**: 需要认证

**路径参数**:
| 参数 | 类型 | 说明 |
|------|------|------|
| conversation_id | string | 会话 ID |

**响应** (200):
```json
{
  "detail": "Conversation deleted"
}
```

---

#### 4.5 更新会话标题

更新指定会话的标题。

**接口**: `PATCH /conversations/{conversation_id}/title`

**请求头**: 需要认证

**路径参数**:
| 参数 | 类型 | 说明 |
|------|------|------|
| conversation_id | string | 会话 ID |

**请求体**:
```json
{
  "conversation": {
    "title": "新标题"
  }
}
```

**响应** (200):
```json
{
  "id": "string",
  "title": "新标题",
  "agent_name": "chat",
  "context_builder_name": "default",
  "meta": {},
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

---

### 5. Agent 模块

#### 5.1 获取内置 Agent 列表

获取所有系统内置的 Agent 列表。

**接口**: `GET /agent/list`

**请求头**: 需要认证

**响应** (200):
```json
[
  {
    "name": "chat",
    "description": "通用对话助手",
    "system_prompt": "你是一个有用的助手...",
    "tool_names": ["web_search", "calculator"]
  }
]
```

---

#### 5.2 获取内置 Agent 详情

获取指定内置 Agent 的详细信息。

**接口**: `GET /agent/builtin/{agent_name}`

**请求头**: 需要认证

**路径参数**:
| 参数 | 类型 | 说明 |
|------|------|------|
| agent_name | string | Agent 名称 |

**响应** (200):
```json
{
  "name": "chat",
  "description": "通用对话助手",
  "system_prompt": "你是一个有用的助手...",
  "tool_names": ["web_search", "calculator"]
}
```

**错误响应** (404):
```json
{
  "detail": "Agent 'chat' not found"
}
```

---

#### 5.3 获取自定义 Agent 列表

获取当前用户创建的所有自定义 Agent 列表。

**接口**: `GET /agent/my`

**请求头**: 需要认证

**响应** (200):
```json
[
  {
    "name": "my_agent",
    "description": "我的自定义助手",
    "system_prompt": "你是一个专业的...",
    "tool_names": ["web_search"]
  }
]
```

---

#### 5.4 获取自定义 Agent 详情

获取当前用户创建的指定 Agent 的详细信息。

**接口**: `GET /agent/my/{agent_name}`

**请求头**: 需要认证

**路径参数**:
| 参数 | 类型 | 说明 |
|------|------|------|
| agent_name | string | Agent 名称 |

**响应** (200):
```json
{
  "name": "my_agent",
  "description": "我的自定义助手",
  "system_prompt": "你是一个专业的...",
  "tool_names": ["web_search"]
}
```

**错误响应** (404):
```json
{
  "detail": "Agent 'my_agent' not found"
}
```

---

#### 5.5 创建自定义 Agent

创建一个新的自定义 Agent。

**接口**: `POST /agent/my`

**请求头**: 需要认证

**请求体**:
```json
{
  "name": "my_agent",
  "description": "我的自定义助手",
  "system_prompt": "你是一个专业的助手，专门用于...",
  "tool_names": ["web_search", "calculator"]
}
```

**字段说明**:
| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| name | string | 是 | Agent 名称，不能包含 `:` |
| description | string | 是 | Agent 描述 |
| system_prompt | string | 是 | 系统 Prompt |
| tool_names | list[string] | 否 | 可用工具名称列表 |

**响应** (201):
```json
{
  "name": "my_agent",
  "description": "我的自定义助手",
  "system_prompt": "你是一个专业的助手，专门用于...",
  "tool_names": ["web_search", "calculator"]
}
```

**错误响应** (409):
```json
{
  "detail": "Agent 'my_agent' already exists"
}
```

---

#### 5.6 更新自定义 Agent

更新已存在的自定义 Agent。

**接口**: `PUT /agent/my/{agent_name}`

**请求头**: 需要认证

**路径参数**:
| 参数 | 类型 | 说明 |
|------|------|------|
| agent_name | string | Agent 名称 |

**请求体** (所有字段可选):
```json
{
  "description": "更新后的描述",
  "system_prompt": "更新后的系统提示",
  "tool_names": ["web_search"]
}
```

**响应** (200):
```json
{
  "name": "my_agent",
  "description": "更新后的描述",
  "system_prompt": "更新后的系统提示",
  "tool_names": ["web_search"]
}
```

**错误响应**:
- 404: Agent 不存在
- 500: 更新失败

---

#### 5.7 删除自定义 Agent

删除指定的自定义 Agent。

**接口**: `DELETE /agent/my/{agent_name}`

**请求头**: 需要认证

**路径参数**:
| 参数 | 类型 | 说明 |
|------|------|------|
| agent_name | string | Agent 名称 |

**响应** (200):
```json
{
  "detail": "Agent 'my_agent' deleted"
}
```

**错误响应** (404):
```json
{
  "detail": "Agent 'my_agent' not found"
}
```

---

### 6. 工具模块 (Tool)

#### 6.1 获取工具列表

获取所有可用工具的定义列表。

**接口**: `GET /tool/list`

**请求头**: 需要认证

**响应** (200):
```json
[
  {
    "name": "web_search",
    "description": "搜索网络信息",
    "parameters": {
      "type": "object",
      "properties": {
        "query": {
          "type": "string",
          "description": "搜索关键词"
        }
      },
      "required": ["query"]
    }
  },
  {
    "name": "calculator",
    "description": "执行数学计算",
    "parameters": {
      "type": "object",
      "properties": {
        "expression": {
          "type": "string",
          "description": "数学表达式"
        }
      },
      "required": ["expression"]
    }
  }
]
```

返回格式为 OpenAI Function Calling 格式。

---

#### 6.2 获取工具详情

获取指定工具的详细定义。

**接口**: `GET /tool/{tool_name}`

**请求头**: 需要认证

**路径参数**:
| 参数 | 类型 | 说明 |
|------|------|------|
| tool_name | string | 工具名称 |

**响应** (200):
```json
{
  "name": "web_search",
  "description": "搜索网络信息",
  "parameters": {
    "type": "object",
    "properties": {
      "query": {
        "type": "string",
        "description": "搜索关键词"
      }
    },
    "required": ["query"]
  }
}
```

**错误响应** (404):
```json
{
  "detail": "Tool 'web_search' not found"
}
```

---

### 7. Context Builder 模块

#### 7.1 获取内置 Context Builder 列表

获取所有系统内置的 Context Builder 列表。

**接口**: `GET /context-builder/list`

**请求头**: 需要认证

**响应** (200):
```json
[
  {
    "name": "default",
    "description": "默认上下文构建器",
    "provider_names": ["conversation_history", "user_profile"]
  }
]
```

---

#### 7.2 获取内置 Context Builder 详情

获取指定内置 Context Builder 的详细信息。

**接口**: `GET /context-builder/builtin/{builder_name}`

**请求头**: 需要认证

**路径参数**:
| 参数 | 类型 | 说明 |
|------|------|------|
| builder_name | string | Context Builder 名称 |

**响应** (200):
```json
{
  "name": "default",
  "description": "默认上下文构建器",
  "provider_names": ["conversation_history", "user_profile"]
}
```

**错误响应** (404):
```json
{
  "detail": "Context builder 'default' not found"
}
```

---

#### 7.3 获取自定义 Context Builder 列表

获取当前用户创建的所有自定义 Context Builder 列表。

**接口**: `GET /context-builder/my`

**请求头**: 需要认证

**响应** (200):
```json
[
  {
    "name": "my_builder",
    "description": "我的上下文构建器",
    "provider_names": ["conversation_history", "knowledge_base"]
  }
]
```

---

#### 7.4 获取自定义 Context Builder 详情

获取当前用户创建的指定 Context Builder 的详细信息。

**接口**: `GET /context-builder/my/{builder_name}`

**请求头**: 需要认证

**路径参数**:
| 参数 | 类型 | 说明 |
|------|------|------|
| builder_name | string | Context Builder 名称 |

**响应** (200):
```json
{
  "name": "my_builder",
  "description": "我的上下文构建器",
  "provider_names": ["conversation_history", "knowledge_base"]
}
```

**错误响应** (404):
```json
{
  "detail": "Context builder 'my_builder' not found"
}
```

---

#### 7.5 创建自定义 Context Builder

创建一个新的自定义 Context Builder。

**接口**: `POST /context-builder/my`

**请求头**: 需要认证

**请求体**:
```json
{
  "name": "my_builder",
  "description": "我的上下文构建器",
  "provider_names": ["conversation_history", "knowledge_base"]
}
```

**字段说明**:
| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| name | string | 是 | Context Builder 名称，不能包含 `:` |
| description | string | 是 | Context Builder 描述 |
| provider_names | list[string] | 否 | 可用的 Context Provider 名称列表 |

**响应** (201):
```json
{
  "name": "my_builder",
  "description": "我的上下文构建器",
  "provider_names": ["conversation_history", "knowledge_base"]
}
```

**错误响应** (409):
```json
{
  "detail": "Context builder 'my_builder' already exists"
}
```

---

#### 7.6 更新自定义 Context Builder

更新已存在的自定义 Context Builder。

**接口**: `PUT /context-builder/my/{builder_name}`

**请求头**: 需要认证

**路径参数**:
| 参数 | 类型 | 说明 |
|------|------|------|
| builder_name | string | Context Builder 名称 |

**请求体** (所有字段可选):
```json
{
  "description": "更新后的描述",
  "provider_names": ["conversation_history"]
}
```

**响应** (200):
```json
{
  "name": "my_builder",
  "description": "更新后的描述",
  "provider_names": ["conversation_history"]
}
```

**错误响应**:
- 404: Context Builder 不存在
- 500: 更新失败

---

#### 7.7 删除自定义 Context Builder

删除指定的自定义 Context Builder。

**接口**: `DELETE /context-builder/my/{builder_name}`

**请求头**: 需要认证

**路径参数**:
| 参数 | 类型 | 说明 |
|------|------|------|
| builder_name | string | Context Builder 名称 |

**响应** (200):
```json
{
  "detail": "Context builder 'my_builder' deleted"
}
```

**错误响应** (404):
```json
{
  "detail": "Context builder 'my_builder' not found"
}
```

---

### 8. Context Provider 模块

#### 8.1 获取 Context Provider 列表

获取所有系统内置的 Context Provider 列表（只读）。

**接口**: `GET /context-provider/list`

**请求头**: 需要认证

**响应** (200):
```json
[
  {
    "name": "conversation_history",
    "description": "提供对话历史上下文",
    "parameters": {
      "max_messages": {
        "type": "integer",
        "description": "最大消息数量",
      },
      "required": []
    }
  },
  {
    "name": "user_profile",
    "description": "提供用户画像上下文",
    "parameters": {}
  },
  {
    "name": "sliding_window",
    "description": "提供滑动窗口上下文",
    "parameters": {
      "window_size": {
          "type": "int",
          "description": "历史消息窗口大小",
          "default": 10,
      },
      "required": []
    }
  }
]
```

---

#### 8.2 获取 Context Provider 详情

获取指定 Context Provider 的详细信息。

**接口**: `GET /context-provider/{provider_name}`

**请求头**: 需要认证

**路径参数**:
| 参数 | 类型 | 说明 |
|------|------|------|
| provider_name | string | Context Provider 名称（不能包含 `:`） |

**响应** (200):
```json
{
  "name": "conversation_history",
  "description": "提供对话历史上下文",
  "parameters": {
    "max_messages": {
      "type": "integer",
      "description": "最大消息数量",
      "default": 10
    }
  }
}
```

**错误响应**:
- 400: `Invalid provider name` - 名称格式错误
- 404: `Context provider 'xxx' not found` - 不存在

---

## 通用说明

### 命名规范

对于自定义资源（Agent、Context Builder），使用以下格式引用：

- **内置资源**: 直接使用名称，如 `chat`, `default`
- **自定义资源**: 使用 `user@example.com:resource_name` 格式

### 时间格式

所有时间字段使用 ISO 8601 格式：
```
2024-01-01T00:00:00Z
```

### 错误响应格式

```json
{
  "detail": "错误描述信息"
}
```

### HTTP 状态码

| 状态码 | 说明 |
|--------|------|
| 200 | 成功 |
| 201 | 创建成功 |
| 400 | 请求参数错误 |
| 403 | 无权限访问 |
| 404 | 资源不存在 |
| 409 | 资源冲突（如已存在） |
| 500 | 服务器内部错误 |

---

## 附录：数据模型

### User (用户)

```json
{
  "id": "string",
  "email": "user@example.com",
  "created_at": "2024-01-01T00:00:00Z",
  "is_active": true
}
```

### Conversation (会话)

```json
{
  "id": "string",
  "title": "对话标题",
  "agent_name": "chat",
  "context_builder_name": "default",
  "meta": {},
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

### Message (消息)

```json
{
  "id": "string",
  "role": "user|assistant",
  "content": "消息内容",
  "tool_calls": []
}
```

### ToolCall (工具调用)

```json
{
  "id": "call_xxx",
  "name": "tool_name",
  "arguments": "{}",
  "status": "pending|completed|failed",
  "tool_result": {
    "id": "string",
    "content": "结果内容"
  }
}
```

### Agent (智能体)

```json
{
  "name": "agent_name",
  "description": "描述",
  "system_prompt": "系统提示",
  "tool_names": ["tool1", "tool2"]
}
```

### ContextBuilder (上下文构建器)

```json
{
  "name": "builder_name",
  "description": "描述",
  "provider_names": ["provider1", "provider2"]
}
```

### ContextProvider (上下文提供者)

```json
{
  "name": "provider_name",
  "description": "描述",
  "parameters": {}
}
```

### Tool (工具)

```json
{
  "name": "tool_name",
  "description": "工具描述",
  "parameters": {
    "type": "object",
    "properties": {},
    "required": []
  }
}
```
