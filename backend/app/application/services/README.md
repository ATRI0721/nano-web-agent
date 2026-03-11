# Services 模块

基于 Redis Stream 的异步服务层，实现用户请求处理、AI 对话编排和工具执行。

## 概述

Services 模块包含三个核心服务，通过 Redis Stream 进行异步通信，实现：
- **DBService**: 持久化用户消息和 AI 响应，维护缓存一致性
- **AgentService**: 编排 AI 对话，管理会话状态
- **ToolService**: 执行工具调用，返回结果

## 模块结构

```
app/services/
├── db.py              # 数据库服务 - 持久化消息
├── agent.py           # Agent 服务 - AI 对话编排
├── tool.py            # 工具服务 - 执行工具调用
└── README.md          # 本文档
```

## 核心组件

### 1. DBService (db.py)

数据库服务，负责监听 Stream 并持久化所有消息。

#### 监听的 Stream

| Stream | 消费者组 | 处理的消息类型 |
|--------|----------|----------------|
| `stream:requests` | `db_group` | UserInputMessage, ToolResultMessage |
| `stream:responses` | `db_resp_group` | AIChunkMessage, ToolCallMessage, FinishMessage |

#### 主要功能

1. **处理用户输入** (UserInputMessage)
   - 保存用户消息到数据库
   - 创建 AI 消息占位符 (status=pending)
   - 发送 StartMessage 触发 Agent 处理

2. **聚合 AI 响应** (AIChunkMessage)
   - 使用 Redis Lua 脚本原子化聚合文本块
   - 支持并发处理，Lua 脚本保证原子性

3. **保存工具调用** (ToolCallMessage)
   - 保存 AI 消息（获取累积的 chunks）
   - 保存 ToolCall 记录到数据库
   - 同步到 ConversationCache

4. **完成对话** (FinishMessage)
   - 从 Redis 获取并清空 AI chunks
   - 保存最终 AI 消息到数据库
   - 同步到 ConversationCache

5. **处理工具结果** (ToolResultMessage)
   - 更新 ToolCall 状态 (success/failure)
   - 保存 ToolResult 记录
   - 同步到 ConversationCache
   - 发送 StartMessage 继续对话

#### 使用示例

```python
from app.services.db import DBService
from app.application.interfaces import IAIChunkBuffer
from app.infrastructure import ConversationCache

# 创建服务实例
db_service = DBService(
    stream_manager=stream_manager,
    chunk_buffer=AIChunkBuffer(redis_client),
    conversation_cache=ConversationCache(redis_client),
)

# 启动服务（监听两个 Stream）
await db_service.start()
```

### 2. AgentService (agent.py)

Agent 服务，负责编排 AI 对话，管理会话状态。

#### 监听的 Stream

| Stream | 消费者组 | 处理的消息类型 |
|--------|----------|----------------|
| `stream:start` | `agent_start_group` | StartMessage |

#### 主要功能

1. **处理 Start 消息**
   - 获取分布式锁（确保同一会话串行化）
   - 从 ConversationCache 获取对话历史（Read-Through 到数据库）
   - 从 AgentRegistry 获取 Agent

2. **与 Agent 对话**
   - 流式处理 LLM 响应
   - 发送三种消息到 RESP_STREAM：
     - **AIChunkMessage**: 文本响应（同时写入 AIChunkBuffer）
     - **ToolCallMessage**: 工具调用请求
     - **FinishMessage**: 对话完成
   - 释放分布式锁

3. **错误处理**
   - 发送 ErrorMessage 到 RESP_STREAM
   - 超时自动释放锁

#### 工作流程

```
StartMessage → 获取锁 → 加载历史 → Agent 聊天 → 发送响应 → 释放锁
                        ↓           ↓
                  Cache/DB      LLM API
```

#### 使用示例

```python
from app.services.agent import AgentService
from app.infrastructure import DistributedLock

# 创建服务实例
agent_service = AgentService(
    stream_manager=stream_manager,
    conversation_cache=conversation_cache,
    chunk_buffer=chunk_buffer,
    distributed_lock=DistributedLock(redis_client),
)

# 启动服务
await agent_service.start()
```

### 3. ToolService (tool.py)

工具执行服务，负责执行工具调用并返回结果。

#### 监听的 Stream

| Stream | 消费者组 | 处理的消息类型 |
|--------|----------|----------------|
| `stream:responses` | `tool_group` | ToolCallMessage |

#### 主要功能

1. **接收工具调用消息**
   - 只处理 ToolCallMessage
   - 忽略其他消息类型

2. **并发执行工具**
   - 使用 asyncio.gather 并发执行所有工具调用
   - 每个工具调用有超时控制（默认 30 秒）
   - 限制最大并发数（默认 10）

3. **返回结果**
   - 发送 ToolResultMessage 到 REQ_STREAM
   - 包含成功/失败状态和结果/错误信息

#### 配置参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `tool_timeout` | 30.0 | 工具执行超时时间（秒） |
| `batch_size` | 5 | 批量处理消息数量 |
| `max_concurrent_requests` | 10 | 最大并发请求数 |

#### 使用示例

```python
from app.services.tool import ToolService

# 创建服务实例
tool_service = ToolService(
    stream_manager=stream_manager,
    consumer_name="tool_service",
    tool_timeout=30.0,
    max_concurrent_requests=10,
)

# 启动服务
await tool_service.start()
```

## 完整消息流转

```
用户请求
   │
   ▼
API Layer ──UserInputMessage──▶ stream:requests
                                       │
                                       ▼
                         DBService (db_group)
                    [保存用户消息 + 创建 AI 消息占位符]
                                       │
                                       ▼
                         StartMessage → stream:start
                                       │
                                       ▼
                         AgentService (agent_start_group)
                    [获取历史 + 分布式锁 + LLM 对话]
                                       │
                    ┌──────────────────┼──────────────────┐
                    ▼                  ▼                  ▼
           AIChunkMessage    ToolCallMessage    FinishMessage
                    │                  │                  │
                    └──────────────────┴──────────────────┘
                                       │
                                       ▼
                             stream:responses
                                       │
                    ┌──────────────────┼──────────────────┐
                    ▼                  ▼                  ▼
           DBService          ToolService         DBService
    [聚合 AI chunks]    [并发执行工具]   [保存最终消息]
                                                     │
                                                     ▼
                                           API Layer (SSE 返回)

[工具执行分支]
ToolCallMessage → ToolService → ToolResultMessage → stream:requests
                                                      │
                                                      ▼
                                             DBService (db_group)
                                        [更新 ToolCall + 发送 Start]
                                                      │
                                                      ▼
                                            循环回到 AgentService
```

## 技术特性

### 并发处理

所有服务都启用并发处理（`max_concurrent=10`），通过以下机制保证数据一致性：

- **DBService**: Lua 脚本保证 chunk 聚合的原子性
- **AgentService**: 分布式锁保证同一会话串行化
- **ToolService**: 工具调用之间无依赖，可并发执行

### 多实例部署

- 使用唯一 `consumer_name` 支持多实例部署
- 消费者组模式保证消息不丢失
- 失败消息不 ACK，自动重试

### 缓存一致性

- AIChunkBuffer: 实时聚合 AI 文本块（Lua 脚本保证原子性）
- ConversationCache: 缓存对话历史和工具调用结果
- DBService 维护 Redis 缓存与数据库的一致性

## 配置

在 `main.py` 中初始化服务：

```python
from app.services.db import DBService
from app.services.agent import AgentService
from app.services.tool import ToolService

# 创建服务实例
db_service = DBService(
    stream_manager=stream_manager,
    chunk_buffer=chunk_buffer,
    conversation_cache=conversation_cache,
)

agent_service = AgentService(
    stream_manager=stream_manager,
    conversation_cache=conversation_cache,
    chunk_buffer=chunk_buffer,
    distributed_lock=distributed_lock,
)

tool_service = ToolService(
    stream_manager=stream_manager,
)

# 启动所有服务
await asyncio.gather(
    db_service.start(),
    agent_service.start(),
    tool_service.start(),
)
```

## 注意事项

1. **Stream 初始化**: 确保 Redis Stream 和消费者组已创建
2. **锁超时**: AgentService 的分布式锁默认超时 300 秒
3. **工具超时**: ToolService 默认工具执行超时 30 秒
4. **消息重试**: 处理失败的消息不会被 ACK，会由其他消费者重试
5. **并发控制**: 并发模式下，消息处理顺序不保证（会话级别由锁保证）

## 相关模块

- `app/bus/`: 消息总线和消息类型定义
- `app/storage/`: 缓存和分布式锁实现
- `app/ai/`: Agent 和工具注册表
- `app/database/`: 数据库 CRUD 操作
