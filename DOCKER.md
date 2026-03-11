# Docker 使用指南

## 快速启动

```bash
# 启动所有服务
docker-compose up -d

# 查看日志
docker-compose logs -f
```

## 服务说明

- **前端**: http://localhost:3000
- **后端 API**: http://localhost:8000
- **API 文档**: http://localhost:8000/docs
- **Redis**: localhost:6379
- **Ollama**: http://localhost:11434

## 环境变量

创建 `.env` 文件：

```env
OPENAI_API_KEY=your-key-here
OPENAI_MODEL=gpt-4
OLLAMA_EMBEDDING_MODEL=quentinz/bge-large-zh-v1.5:latest
```

## 常用命令

```bash
# 停止服务
docker-compose down

# 停止并删除数据卷
docker-compose down -v

# 重新构建
docker-compose build --no-cache
```

## 首次启动需要拉取模型

```bash
docker exec -it nano-web-agent-ollama ollama pull quentinz/bge-large-zh-v1.5:latest
```
