# Database Module

数据库模块负责应用程序的数据持久化、数据模型定义和 CRUD 操作。

## 模块结构

```
database/
├── db.py         # 数据库连接和会话管理
├── schema.py     # 数据模型定义
├── crud.py       # CRUD 操作函数
└── README.md     # 模块文档
```

## 文件说明

### db.py

数据库连接和会话管理模块。

**主要功能：**
- 创建 SQLite 数据库引擎
- 提供数据库会话获取函数（依赖注入和上下文管理器两种方式）
- 自动创建数据库表

**核心函数：**

| 函数 | 说明 | 使用场景 |
|------|------|---------|
| `get_session_db()` | 获取数据库会话（生成器） | FastAPI 依赖注入 |
| `get_session()` | 获取数据库会话（上下文管理器） | with 语句中使用 |
| `create_db_session()` | 创建新的数据库会话实例 | 需要手动管理会话时 |

**使用示例：**

```python
# 方式 1: FastAPI 依赖注入（推荐）
from fastapi import Depends
from app.database.db import get_session_db

@router.get("/users")
def get_users(session: Session = Depends(get_session_db)):
    users = session.exec(select(User)).all()
    return users

# 方式 2: 上下文管理器
from app.database.db import get_session

with get_session() as session:
    users = session.exec(select(User)).all()

# 方式 3: 手动管理（需要手动提交和关闭）
from app.database.db import create_db_session

session = create_db_session()
try:
    # 执行数据库操作
    session.commit()
finally:
    session.close()
```

### schema.py

数据模型定义模块，使用 SQLModel 定义所有数据库表结构。

**数据模型：**

#### User（用户）
- `id`: 用户唯一标识（UUID）
- `email`: 邮箱地址（唯一索引）
- `hashed_password`: 加密后的密码
- `created_at`: 创建时间
- `is_active`: 账户是否激活
- `conversations`: 关联的对话列表

#### Conversation（对话）
- `id`: 对话唯一标识（UUID）
- `title`: 对话标题（默认："新对话"）
- `meta_data`: 元数据（可选）
- `created_at`: 创建时间
- `updated_at`: 更新时间（自动更新）
- `user_id`: 所属用户 ID（外键，索引）
- `user`: 关联的用户
- `messages`: 关联的消息列表

#### Message（消息）
- `id`: 消息唯一标识（UUID）
- `created_at`: 创建时间
- `role`: 角色（user/assistant/system）
- `content`: 消息内容（支持长文本）
- `status`: 状态（pending/success/failed）
- `conversation_id`: 所属对话 ID（外键，索引）
- `conversation`: 关联的对话
- `tool_calls`: 关联的工具调用列表

#### ToolCall（工具调用）
- `id`: 工具调用唯一标识（UUID）
- `tool_call_id`: 业务层面的工具调用 ID（如 OpenAI 返回的 ID，唯一索引）
- `name`: 工具名称
- `arguments`: 工具参数（JSON 字符串，支持长文本）
- `status`: 状态（pending/success/failed）
- `error_message`: 错误信息（可选）
- `created_at`: 创建时间
- `finished_at`: 完成时间（可选）
- `message_id`: 所属消息 ID（外键，索引）
- `message`: 关联的消息
- `tool_result`: 关联的工具执行结果

#### ToolResult（工具执行结果）
- `id`: 结果唯一标识（UUID）
- `tool_call_id`: 关联的工具调用 ID（外键，唯一索引）
- `content`: 执行结果内容（支持长文本）
- `created_at`: 创建时间
- `tool_call`: 关联的工具调用

**关系图：**

```
User (1) ----< (N) Conversation (1) ----< (N) Message (1) ----< (N) ToolCall (1) ---- (1) ToolResult
```

### crud.py

CRUD 操作函数模块，提供对数据库的增删改查操作。

**用户操作：**

| 函数 | 说明 |
|------|------|
| `add_user(user_data, session)` | 添加新用户 |
| `get_user_by_email(email, session)` | 根据邮箱获取用户 |
| `update_user(user, user_data, session)` | 更新用户信息 |
| `delete_user(user, session)` | 删除用户 |

**对话操作：**

| 函数 | 说明 |
|------|------|
| `add_conversation(user_id, session, title)` | 添加新对话 |
| `delete_conversation(conversation, session)` | 删除对话 |

**消息操作：**

| 函数 | 说明 |
|------|------|
| `add_message(message, session)` | 添加新消息 |
| `get_message(message_id, session)` | 根据 ID 获取消息 |

**工具调用操作：**

| 函数 | 说明 |
|------|------|
| `add_tool_call(message_id, tool_call_id, name, arguments, session, status)` | 添加工具调用 |
| `get_tool_call_by_id(message_id, tool_call_id, session)` | 根据 ID 获取工具调用 |
| `update_tool_call_status(message_id, tool_call_id, status, session, error_message)` | 更新工具调用状态 |

**工具结果操作：**

| 函数 | 说明 |
|------|------|
| `add_tool_result(tool_call_id, content, session)` | 添加工具执行结果 |

## 使用示例

### 完整的用户对话流程

```python
from app.database.db import get_session
from app.database.crud import (
    add_user, get_user_by_email,
    add_conversation, add_message
)
from app.database.schema import Message

# 1. 创建用户
with get_session() as session:
    user = add_user(
        user_data=UserCreate(email="user@example.com", password="password"),
        session=session
    )

# 2. 创建对话
with get_session() as session:
    conversation = add_conversation(
        user_id=user.id,
        session=session,
        title="我的第一个对话"
    )

# 3. 添加消息
with get_session() as session:
    message = Message(
        role="user",
        content="你好！",
        conversation_id=conversation.id
    )
    add_message(message=message, session=session)
```

### 工具调用流程

```python
from app.database.db import get_session
from app.database.crud import (
    add_tool_call, get_tool_call_by_id,
    update_tool_call_status, add_tool_result
)

# 1. 创建工具调用记录
with get_session() as session:
    tool_call = add_tool_call(
        message_id=message.id,
        tool_call_id="call_abc123",
        name="search",
        arguments='{"query": "天气"}',
        session=session,
        status="pending"
    )

# 2. 更新工具调用状态
with get_session() as session:
    updated_call = update_tool_call_status(
        message_id=message.id,
        tool_call_id="call_abc123",
        status="success",
        session=session
    )

# 3. 添加工具执行结果
with get_session() as session:
    result = add_tool_result(
        tool_call_id=tool_call.id,
        content="今天天气晴朗",
        session=session
    )
```

## 数据库配置

数据库文件位于：`{BASE_DIR}/data/app.db`

配置在 `app.core.config.config.BASE_DIR` 中定义。

## 注意事项

1. **密码加密**：当前代码中密码未加密（见 crud.py 第 40、85 行的 TODO 注释），生产环境必须实现密码加密
2. **级联删除**：所有关系都配置了级联删除，删除用户时会自动删除其所有对话、消息等
3. **会话管理**：推荐使用 `get_session_db()` 进行依赖注入，自动处理事务和会话关闭
4. **索引优化**：外键字段和常用查询字段已添加索引以优化查询性能

## 技术栈

- **SQLModel**: 基于 Pydantic 和 SQLAlchemy 的 ORM
- **SQLite**: 轻量级关系数据库
- **SQLAlchemy**: 底层数据库工具包
