# Nano Web Agent

一个基于事件总线的 AI 智能体 Web 应用，提供智能对话、工具调用和子代理协作功能。

## 项目概述

Nano Web Agent 是一个全栈 AI 应用，采用现代化的技术栈构建：

- **后端**：基于 FastAPI 的高性能异步 Web 框架
- **前端**：使用 React 19 + TypeScript + Vite 构建的现代化 SPA
- **AI 集成**：支持 OpenAI API 和 MCP (Model Context Protocol) 工具
- **架构**：事件驱动架构，依赖注入，微服务风格

## 技术栈

### 后端
- **Web 框架**：FastAPI 0.129.0
- **数据库**：SQLite (通过 SQLModel/SQLAlchemy)
- **缓存**：Redis
- **AI/LLM**：OpenAI API, MCP 协议
- **向量数据库**：ChromaDB
- **认证**：JWT (JSON Web Tokens) + bcrypt

### 前端
- **框架**：React 19.2.0
- **构建工具**：Vite 7.3.1
- **语言**：TypeScript 5.9.3
- **路由**：React Router DOM 7.13.1
- **UI 组件**：Radix UI + Tailwind CSS 4.2.1
- **状态管理**：Zustand 5.0.11
- **表单**：React Hook Form + Zod
- **主题**：next-themes (支持深色模式)

## 项目结构

```
nano-web-agent/
├── backend/                 # Python FastAPI 后端
│   ├── app/
│   │   ├── ai/             # AI 相关功能
│   │   │   ├── tools/      # 工具注册表和 MCP 集成
│   │   │   ├── prompts/    # 内置提示词模板
│   │   │   └── skills/     # 技能系统
│   │   ├── apis/           # API 路由
│   │   ├── application/    # 应用服务层
│   │   ├── core/           # 核心配置和工具
│   │   ├── database/       # 数据库模型和操作
│   │   └── infrastructure/ # 基础设施
│   ├── tests/              # 测试文件
│   ├── data/               # 数据存储目录
│   ├── logs/               # 日志文件
│   └── requirements.txt    # Python 依赖
│
└── frontend/               # React 前端
    ├── src/
    │   ├── apis/          # API 客户端
    │   ├── components/    # React 组件
    │   ├── pages/         # 页面组件
    │   ├── services/      # 业务服务
    │   ├── stores/        # Zustand 状态管理
    │   ├── types/         # TypeScript 类型定义
    │   ├── utils/         # 工具函数
    │   ├── hooks/         # 自定义 Hooks
    │   └── lib/           # 第三方库配置
    └── package.json       # Node.js 依赖
```

## 快速开始

### 前置要求

- Python 3.10+
- Node.js 18+
- Redis (可选，用于缓存)
- OpenAI API Key

### 环境配置

在项目根目录创建 `.env` 文件：

```env
# 后端配置
SECRET_KEY=your-secret-key-here
OPENAI_API_KEY=your-openai-api-key
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4

# 可选配置
REDIS_URL=redis://localhost:6379
FRONTEND_URL=http://localhost:5173
```

### 后端安装与运行

```bash
# 进入后端目录
cd backend

# 创建虚拟环境
python -m venv .venv

# 激活虚拟环境
# Windows:
.venv\Scripts\activate
# Linux/Mac:
source .venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 运行开发服务器
uvicorn app.main:app --reload --port 8000
```

后端 API 文档将在 http://localhost:8000/docs 可用

### 前端安装与运行

```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install

# 运行开发服务器
npm run dev
```

前端应用将在 http://localhost:5173 运行

## 功能特性

### 核心功能
- 🔐 **用户认证**：JWT Token 认证，支持登录/注册
- 💬 **智能对话**：与 AI 代理进行多轮对话
- 🛠️ **工具调用**：集成多种工具（搜索、网页抓取等）
- 🤖 **子代理协作**：支持创建和管理子代理任务
- 🎨 **深色模式**：支持明暗主题切换
- 📊 **状态管理**：实时响应式状态更新

### 技术特性
- ⚡ **异步处理**：基于 FastAPI 的高性能异步处理
- 🎯 **事件驱动**：事件总线架构实现组件解耦
- 💉 **依赖注入**：使用 dependency-injector 实现松耦合
- 🔄 **实时通信**：支持流式响应
- 📝 **类型安全**：前后端全 TypeScript/类型提示

## API 端点

### 认证
- `POST /api/v1/auth/register` - 用户注册
- `POST /api/v1/auth/login` - 用户登录
- `GET /api/v1/auth/me` - 获取当前用户信息

### 对话
- `POST /api/v1/chat/messages` - 发送消息
- `GET /api/v1/chat/conversations` - 获取对话列表
- `GET /api/v1/chat/conversations/{id}` - 获取对话详情

### 代理
- `GET /api/v1/agents` - 获取代理列表
- `POST /api/v1/agents` - 创建代理
- `DELETE /api/v1/agents/{id}` - 删除代理

### 健康检查
- `GET /health` - 服务健康状态
- `GET /` - API 信息

## 开发指南

### 运行测试

```bash
# 后端测试
cd backend
pytest

# 前端测试
cd frontend
npm run test
```

### 构建生产版本

```bash
# 前端构建
cd frontend
npm run build

# 运行生产服务器
npm run preview
```

## 配置说明

### MCP 工具配置

在 `backend/app/ai/tools/mcp/mcp_servers.yaml` 中配置 MCP 服务器：

```yaml
mcp_servers:
  - name: example-server
    command: python
    args: [-m, example_mcp_server]
    env:
      API_KEY: "your-api-key"
```

### Redis 配置

如需使用 Redis 缓存，确保 Redis 服务运行并设置 `REDIS_URL` 环境变量。

## 许可证

MIT License