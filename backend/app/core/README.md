# Core 模块

## 概述

Core 模块是应用程序的核心基础模块，提供配置管理、安全认证、日志记录、依赖注入和通用工具函数等基础功能。

## 文件结构

```
app/core/
├── __init__.py
├── config.py      # 应用配置管理
├── security.py    # 安全认证和密码管理
├── logger.py      # 日志配置
├── deps.py        # FastAPI 依赖注入
└── utils.py       # 通用工具函数
```

## 模块说明

### config.py - 配置管理

使用 Pydantic Settings 管理应用配置，从环境变量和 `.env` 文件加载配置项。

**主要配置项：**
- `API_V1_STR`: API 版本前缀（默认：`/api/v1`）
- `FRONTEND_URL`: 前端地址（默认：`http://localhost:5173`）
- `REDIS_URL`: Redis 连接地址
- `SECRET_KEY`: JWT 密钥（必填）
- `OPENAI_API_KEY`: OpenAI API 密钥（必填）
- `OPENAI_BASE_URL`: OpenAI API 基础 URL（必填）
- `OPENAI_MODEL`: OpenAI 模型名称（必填）
- `ALGORITHM`: JWT 算法（默认：`HS256`）
- `ACCESS_TOKEN_EXPIRE_MINUTES`: 访问令牌过期时间（默认：3 天）

**使用示例：**
```python
from app.core.config import config

# 获取配置
api_key = config.OPENAI_API_KEY
redis_url = config.REDIS_URL
```

---

### security.py - 安全认证

提供 JWT 令牌创建/验证和密码哈希/验证功能。

**主要函数：**

| 函数 | 说明 |
|------|------|
| `create_access_token(subject: str)` | 为用户创建访问令牌（默认 3 天有效） |
| `decode_token(token: str)` | 解码并验证 JWT 令牌，返回用户 ID |
| `verify_password(plain_password, hashed_password)` | 验证明文密码与哈希密码是否匹配 |
| `get_password_hash(password)` | 对明文密码进行哈希处理 |

**使用示例：**
```python
from app.core.security import create_access_token, verify_password

# 创建访问令牌
token = create_access_token(user_id)

# 验证密码
is_valid = verify_password(plain_password, hashed_password)
```

---

### logger.py - 日志配置

基于 Loguru 的日志配置，支持控制台彩色输出和文件日志轮转。

**日志特性：**
- 控制台输出（INFO 级别，彩色格式）
- 通用日志文件（DEBUG 级别，保留 30 天）
- 错误日志文件（ERROR 级别，保留 90 天）
- 每天午夜自动轮转
- 旧日志自动压缩为 zip 格式

**使用示例：**
```python
from app.core.logger import logger

logger.info("用户登录成功")
logger.error("数据库连接失败", exc_info=True)
logger.debug(f"处理请求: {request_data}")
```

---

### deps.py - 依赖注入

提供 FastAPI 可复用的依赖注入函数，用于认证用户、获取会话和会话管理器。

**类型别名：**

| 类型 | 说明 |
|------|------|
| `SessionDep` | 数据库会话依赖 |
| `TokenDep` | JWT 令牌依赖 |
| `CurrentUser` | 当前认证用户 |
| `CurrentConversation` | 当前用户的会话 |
| `StreamManagerDep` | Redis 流管理器 |

**使用示例：**
```python
from fastapi import APIRouter, Depends
from app.core.deps import SessionDep, CurrentUser

@router.get("/profile")
def get_profile(session: SessionDep, current_user: CurrentUser):
    return {"username": current_user.username}
```

---

### utils.py - 工具函数

提供常用工具函数，用于 UUID 生成、时间戳获取、验证码生成和唯一消费者名称生成。

**主要函数：**

| 函数 | 说明 |
|------|------|
| `generate_uuid()` | 生成随机 UUID v4 字符串 |
| `get_time()` | 获取当前 UTC 时间 |
| `generate_code(length=6)` | 生成数字验证码（默认 6 位） |
| `generate_unique_consumer_name(service_name)` | 生成唯一的消费者名称（用于分布式部署） |

**使用示例：**
```python
from app.core.utils import generate_uuid, generate_code

# 生成 UUID
user_id = generate_uuid()

# 生成验证码
code = generate_code(length=6)

# 生成唯一消费者名称
consumer_name = generate_unique_consumer_name("agent_service")
# 输出示例: agent_service@host-01_a3f2b1
```

---

## 依赖关系

```
config.py → 无依赖
logger.py → config.py
security.py → config.py
utils.py → logger.py
deps.py → security.py, logger.py
```

## 注意事项

1. **必填环境变量**：使用前必须在 `.env` 文件或环境变量中设置 `SECRET_KEY`、`OPENAI_API_KEY`、`OPENAI_BASE_URL` 和 `OPENAI_MODEL`

2. **日志目录**：首次运行会自动在项目根目录创建 `logs` 目录

3. **密码安全**：使用 bcrypt 算法进行密码哈希，确保安全性

4. **JWT 令牌**：默认有效期为 3 天，可在配置中修改 `ACCESS_TOKEN_EXPIRE_MINUTES`
