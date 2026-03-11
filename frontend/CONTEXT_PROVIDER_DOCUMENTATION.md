# Context Provider 使用指南

本文档说明前端如何配置和使用上下文提供者（Context Providers）。

## 什么是 Context Provider？

Context Provider 负责为 Agent 获取和注入额外的上下文信息（如历史对话、用户记忆、知识库等），帮助 Agent 生成更准确的响应。

## 使用方式

### 使用内置 Context Builder

内置 Context Builder 已预配置好所有参数，**无需提供额外配置**。

在创建对话时直接指定 builder 名称即可：

```json
POST /conversations/
{
  "conversation": {
    "agent_name": "chat",
    "context_builder_name": "default",
    "title": "我的对话"
  }
}
```

可用的内置 Builder 详见下文「内置 Context Builders」列表。

### 创建自定义 Context Builder

如内置 Builder 无法满足需求，可以创建自定义 Context Builder 并配置 providers：

```json
POST /context-builder/my
{
  "name": "my_rag_builder",
  "description": "带知识库检索的上下文构建器",
  "provider_names": ["history", "rag"],
  "provider_configs": {
    "rag": {
      "rag_collection_name": "my_docs",
      "rag_n_results": 10
    }
  }
}
```

然后在创建对话时使用自定义 builder：

```json
POST /conversations/
{
  "conversation": {
    "agent_name": "chat",
    "context_builder_name": "my_rag_builder",
    "title": "文档助手"
  }
}
```

---

## 可用的 Context Providers

以下 providers 可在自定义 Context Builder 的 `provider_configs` 中配置：

### HistoryProvider (`history`)

获取当前对话的历史消息。

**无需配置参数**，自动从 conversation 获取历史。

---

### SlidingWindow (`sliding_window`)

限制保留的历史消息数量。

**配置参数**：

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `window_size` | integer | 10 | 保留的消息数量 (1-1000) |

**配置示例**：
```json
{
  "provider_configs": {
    "sliding_window": {
      "window_size": 50
    }
  }
}
```

---

### MemoryProvider (`memory`)

获取用户的长期和短期记忆。

**配置参数**：

| 参数 | 类型 | 默认值 | 可选值 | 说明 |
|------|------|--------|--------|------|
| `memory_type` | string | "all" | all / long_term / short_term | 记忆类型 |

**配置示例**：
```json
{
  "provider_configs": {
    "memory": {
      "memory_type": "long_term"
    }
  }
}
```

---

### RAGProvider (`rag`)

从向量数据库检索相关文档。

**配置参数**：

| 参数 | 类型 | 必需 | 默认值 | 说明 |
|------|------|------|--------|------|
| `rag_collection_name` | string | 是 | - | 向量数据库集合名称 |
| `rag_n_results` | integer | 否 | 5 | 返回结果数量 (1-20) |
| `rag_where` | object | 否 | null | 元数据过滤条件 |

**配置示例**：
```json
{
  "provider_configs": {
    "rag": {
      "rag_collection_name": "python_docs",
      "rag_n_results": 5
    }
  }
}
```

带过滤条件：
```json
{
  "provider_configs": {
    "rag": {
      "rag_collection_name": "docs",
      "rag_where": {
        "category": "tech"
      }
    }
  }
}
```

---

### SubagentResultProvider (`subagent_result`)

获取子代理执行结果。

**无需配置参数**。

---

## 内置 Context Builders

系统内置以下 Context Builder，**无需配置即可使用**：

| 名称 | 包含的 Providers | 说明 |
|------|-----------------|------|
| `default` | history, sliding_window | 基础对话上下文 |
| `with_memory` | history, sliding_window, memory | 包含用户记忆 |
| `with_rag` | history, sliding_window, rag | 包含知识库检索 |
| `full` | history, sliding_window, memory, rag, subagent_result | 完整上下文 |

**注意**：内置 Builder 的 `rag` provider 需要在对话的 `meta` 中指定集合名称才能生效。如需使用 RAG，建议创建自定义 Context Builder 并配置 `rag_collection_name`。

---

## 完整配置示例

### 示例 1：使用内置 Builder

```json
POST /conversations/
{
  "conversation": {
    "agent_name": "chat",
    "context_builder_name": "with_memory",
    "title": "智能助手"
  }
}
```

### 示例 2：创建带 RAG 的自定义 Builder

```json
POST /context-builder/my
{
  "name": "tech_doc_helper",
  "description": "技术文档助手",
  "provider_names": ["history", "sliding_window", "rag"],
  "provider_configs": {
    "sliding_window": {
      "window_size": 30
    },
    "rag": {
      "rag_collection_name": "tech_docs",
      "rag_n_results": 5
    }
  }
}
```

### 示例 3：创建带记忆和 RAG 的完整 Builder

```json
POST /context-builder/my
{
  "name": "full_assistant",
  "description": "全能助手",
  "provider_names": ["history", "sliding_window", "memory", "rag"],
  "provider_configs": {
    "sliding_window": {
      "window_size": 50
    },
    "memory": {
      "memory_type": "all"
    },
    "rag": {
      "rag_collection_name": "knowledge_base",
      "rag_n_results": 3
    }
  }
}
```

---

## API 参考

### Context Builder 管理

- `GET /context-builder/list` - 获取所有内置 Context Builder
- `GET /context-builder/builtin/{name}` - 获取内置 Builder 详情
- `GET /context-builder/my` - 获取我的自定义 Builder 列表
- `POST /context-builder/my` - 创建自定义 Builder
- `PUT /context-builder/my/{name}` - 更新自定义 Builder
- `DELETE /context-builder/my/{name}` - 删除自定义 Builder

### 对话管理

- `POST /conversations/` - 创建对话（指定 `agent_name` 和 `context_builder_name`）
