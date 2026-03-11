# Infrastructure 模块

基础设施层 - 提供应用层接口的具体实现

## 概述

本模块提供了以下功能的具体实现：

- **AI 输出块缓冲** - 使用 Redis List 结构缓存 AI 流式输出
- **对话历史缓存** - 使用 Read-Through 策略缓存对话历史
- **分布式锁** - 基于 Redis 的分布式锁实现

## 模块结构

```
app/infrastructure/
├── ai_chunks/               # AI 输出块缓冲实现
│   ├── redis_impl.py       # Redis 实现
│   ├── memory_impl.py      # 内存实现
│   └── __init__.py
├── conversation/            # 对话历史缓存实现
│   ├── conversation.py     # 会话缓存
│   ├── persistence.py      # 持久化存储
│   ├── conversation_storage.py  # 统一存储服务
│   └── __init__.py
├── distributed_lock.py      # 分布式锁实现
├── __init__.py
└── README.md                # 本文档
```

## 架构说明

基础设施层依赖于应用层（`app.application`）的接口定义：

- `IAIChunkBuffer` - AI 块缓冲区接口
- `IConversationCache` - 会话缓存接口
- `IConversationStorage` - 会话存储接口
- `IDistributedLock` - 分布式锁接口

## 核心组件

### 1. RedisClient - Redis 客户端单例

提供全局共享的 Redis 异步客户端，使用连接池管理。

**特性：**
- 单例模式，全局共享一个客户端实例
- 自动连接池管理
- 支持异步操作

**使用示例：**

```python
from app.storage import RedisClient

# 应用启动时初始化
await RedisClient.initialize()

# 获取客户端
client = RedisClient.get_client()
await client.set("key", "value")
value = await client.get("key")

# 应用关闭时清理
await RedisClient.close()
```

**配置：**

通过 `app.core.config.config.REDIS_URL` 配置 Redis 连接地址。

---

### 2. AIChunksBuffer - AI 输出块缓冲

使用 Redis List 结构存储 AI 流式输出的数据块。

**特性：**
- 支持添加单个或多个数据块
- 自动过期机制（默认 30 分钟）
- 异步操作

**使用示例：**

```python
from app.storage import AIChunksBuffer

# 创建缓冲区实例
buffer = AIChunksBuffer(redis_client)

# 添加单个数据块
await buffer.append(request_id, chunk_data)

# 批量添加数据块
await buffer.extend(request_id, chunk_list)

# 读取所有数据块
chunks = await buffer.get_all(request_id)

# 读取后自动删除
chunks = await buffer.get_all(request_id, auto_delete=True)

# 删除缓冲区
await buffer.delete(request_id)
```

**Redis 数据结构：**

- Key: `ai_chunks:{request_id}`
- 结构: Redis List
- TTL: 1800 秒（30 分钟）

---

### 3. ConversationCache - 对话历史缓存

使用 Read-Through 策略缓存对话历史，优先从缓存读取，缓存未命中时从数据库加载。

**特性：**
- Read-Through 缓存策略
- 自动数据库回源
- 数据模型转换（DB Model ↔ Agent Schema）
- TTL 管理（默认 1 小时）

**使用示例：**

```python
from app.storage import ConversationCache

# 创建缓存实例
cache = ConversationCache(redis_client, db_session)

# 获取对话历史（自动处理缓存回源）
messages = await cache.get(conversation_id)

# 获取并转换为特定格式
from app.api.schema import AgentMessage
messages = await cache.get(conversation_id, schema=AgentMessage)

# 更新缓存（如数据库更新后调用）
await cache.update(conversation_id)

# 使缓存失效
await cache.invalidate(conversation_id)

# 预热缓存（提前加载到缓存）
await cache.warm_up(conversation_id)
```

**Redis 数据结构：**

- Key: `conversation:{conversation_id}`
- 结构: Redis String (JSON)
- TTL: 3600 秒（1 小时）

**数据转换：**

缓存自动处理以下转换：
- **从数据库读取**: `DB Model` → `Dict/List`
- **缓存存储**: JSON 序列化
- **返回给调用者**: 根据 `schema` 参数转换为目标格式

---

### 4. DistributedLock - 分布式锁

基于 Redis 实现的分布式锁，支持自动续期和上下文管理器。

**特性：**
- 非阻塞锁获取
- 自动续期（看门狗机制）
- 超时自动释放
- 支持上下文管理器
- 防止持有者过期后误释放

**使用示例：**

```python
from app.storage import DistributedLock

# 创建锁实例
lock = DistributedLock(redis_client)

# 基础用法
acquired = await lock.acquire("resource_key", ttl=10, auto_renewal=True)
if acquired:
    try:
        # 执行业务逻辑
        await do_something()
    finally:
        await lock.release("resource_key")

# 使用上下文管理器（推荐）
async with lock.acquire_context("resource_key", ttl=10, auto_renewal=True):
    # 执行业务逻辑
    await do_something()
    # 自动释放锁

# 不使用自动续期
async with lock.acquire_context("resource_key", ttl=10, auto_renewal=False):
    # 长时间操作可能导致锁过期
    await long_running_operation()
```

**参数说明：**

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `resource_key` | str | - | 资源标识符 |
| `ttl` | int | 10 | 锁过期时间（秒） |
| `auto_renewal` | bool | True | 是否自动续期 |

**Redis 数据结构：**

- Key: `lock:{resource_key}:{uuid}`
- 结构: Redis String
- Value: 持有者标识符
- TTL: 根据 `ttl` 参数设置

**注意事项：**

1. 使用自动续期时，确保在 TTL 时间内完成操作
2. 长时间操作建议使用较大的 TTL 或启用自动续期
3. 锁的获取是非阻塞的，未获取到锁返回 `False`
4. 上下文管理器会自动释放锁，即使发生异常

---

## 依赖关系

本模块依赖以下内部模块：

- `app.core.config` - 配置管理
- `app.core.logger` - 日志记录
- `app.models.conversation` - 对话数据模型
- `app.api.schema` - API Schema 定义

外部依赖：

- `redis` - Redis 异步客户端
- `sqlalchemy` - 数据库 ORM

## 初始化顺序

应用启动时应按以下顺序初始化：

```python
from app.storage import RedisClient

# 1. 初始化 Redis 客户端
await RedisClient.initialize()

# 2. 其他模块即可使用 RedisClient
from app.storage import AIChunksBuffer, ConversationCache, DistributedLock
```

应用关闭时：

```python
# 关闭 Redis 客户端
await RedisClient.close()
```

## 最佳实践

### 1. 资源管理

- 始终在应用启动时调用 `RedisClient.initialize()`
- 始终在应用关闭时调用 `RedisClient.close()`
- 使用上下文管理器管理分布式锁

### 2. 缓存策略

- **读多写少场景**: 使用 ConversationCache 的 Read-Through 策略
- **临时数据**: 使用 AIChunksBuffer 并设置合适的 TTL
- **热点数据**: 考虑预热缓存（`warm_up`）

### 3. 锁使用

- 优先使用 `acquire_context()` 上下文管理器
- 长时间操作启用 `auto_renewal`
- 设置合理的 TTL 避免死锁
- 确保锁在异常情况下也能释放

### 4. 错误处理

```python
# 捕获连接错误
try:
    chunks = await buffer.get(request_id)
except RedisError as e:
    logger.error(f"Redis error: {e}")
    # 回源到数据库或其他降级策略
    chunks = await load_from_db(request_id)

# 捕获锁获取失败
if not await lock.acquire(key):
    logger.warning(f"Failed to acquire lock: {key}")
    # 处理锁冲突
    return "Resource is busy"
```

## 性能考虑

1. **连接池**: RedisClient 使用连接池，避免频繁创建连接
2. **Pipeline**: 批量操作考虑使用 Redis Pipeline
3. **TTL 设置**: 根据数据更新频率合理设置 TTL
4. **缓存预热**: 对于已知热点数据，提前加载到缓存

## 监控和调试

启用日志后可以看到：

```
[INFO] Redis client initialized: redis://localhost:6379
[INFO] Cache hit: conversation:12345
[INFO] Cache miss: conversation:67890, loading from database
[INFO] Lock acquired: lock:resource:abc123
[INFO] Lock released: lock:resource:abc123
```

## 常见问题

### Q: 如何处理 Redis 连接失败？

A: 捕获 `RedisError` 异常并实现降级策略，如直接查询数据库。

### Q: 缓存数据如何与数据库保持一致？

A: 数据库更新后调用 `ConversationCache.update()` 方法更新缓存。

### Q: 分布式锁会死锁吗？

A: 不会，锁有 TTL 自动过期机制。但仍需设置合理的 TTL 并确保业务逻辑正确。

## 版本历史

- **v1.0.0** - 初始版本，实现基础功能
  - Redis 客户端单例
  - AI 输出块缓冲
  - 对话历史缓存
  - 分布式锁
