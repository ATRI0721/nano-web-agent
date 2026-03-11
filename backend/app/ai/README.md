# AI Module

AI 模块提供了基于大语言模型（LLM）的智能对话和工具调用能力。

## 模块架构

```
app/ai/
├── agents/          # Agent 实现
├── llm/             # LLM 客户端
├── tools/           # 工具系统
├── skills/          # 技能加载器
├── context.py       # 上下文构建
├── schema.py        # 数据模型
└── README.md        # 本文档
```

## 核心组件

### 1. Agents（智能体）

Agent 是封装了特定能力和工具配置的智能体，可以处理特定类型的对话任务。

#### BaseAgent

所有 Agent 的基类，定义了 Agent 的核心接口：

```python
class BaseAgent(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        """Agent 名称"""
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """Agent 描述"""
        pass

    async def chat(
        self,
        messages: list[dict[str, Any]],
        llm: BaseLLM,
        **kwargs: Any,
    ) -> AsyncGenerator[AgentResponse, None]:
        """与 Agent 对话，支持流式响应"""
        pass
```

#### ChatAgent

默认的聊天 Agent，具备以下能力：

- **网络搜索**：使用 DuckDuckGo 搜索最新信息
- **内容获取**：从 URL 获取可读内容
- **智能对话**：提供友好、准确的回答

**使用示例**：

```python
from app.ai.agents.registry import agent_registry

# 获取 chat agent
chat_agent = agent_registry.get_agent("chat")

# 进行对话
async for response in chat_agent.chat(messages, llm):
    if response.type == "text":
        print(response.content)
    elif response.type == "tool_calls":
        # 处理工具调用
        pass
```

#### AgentRegistry

全局 Agent 注册表，管理所有可用的 Agent：

```python
# 获取所有 Agent 名称
names = agent_registry.agent_names

# 获取 Agent 描述列表
descriptions = agent_registry.agent_descriptions

# 获取特定 Agent
agent = agent_registry.get_agent("chat")
```

### 2. LLM（大语言模型客户端）

#### BaseLLM

LLM 客户端的抽象基类，支持流式响应和工具调用：

```python
class BaseLLM(ABC):
    @abstractmethod
    async def chat(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
        **kwargs: Any,
    ) -> AsyncGenerator[AgentResponse, None]:
        """发送聊天请求，返回流式响应"""
        pass
```

#### OpenAILLM

OpenAI 兼容的 LLM 实现，支持：

- OpenAI API
- Azure OpenAI
- 本地模型（如 Ollama、LM Studio）
- 任何兼容 OpenAI API 格式的服务

**初始化**：

```python
from app.ai.llm.openai_llm import openai_llm

# 使用全局实例
llm = openai_llm
```

**配置**（在 `app/core/config.py` 中）：

```python
OPENAI_API_KEY: str = "your-api-key"
OPENAI_BASE_URL: str = "https://api.openai.com/v1"
OPENAI_MODEL: str = "gpt-4"
```

### 3. Tools（工具系统）

工具是 Agent 可以使用的外部能力，如搜索、查询天气等。

#### BaseTool

工具的基类，提供了参数验证和 schema 转换功能：

```python
class Tool(BaseTool):
    @property
    def name(self) -> str:
        """工具名称"""
        pass

    @property
    def description(self) -> str:
        """工具描述，用于 LLM 理解工具用途"""
        pass

    @property
    def parameters(self) -> dict[str, Any]:
        """参数的 JSON Schema 定义"""
        pass

    async def execute(self, **kwargs: Any) -> str:
        """执行工具"""
        pass
```

#### 内置工具

##### WeatherTool（天气工具）

获取指定地点和日期的天气预报：

```python
# 使用示例
from app.ai.tools.registry import tool_registry

result = await tool_registry.execute(
    "get_weather",
    {"location": "北京", "daysOffset": 1}
)
```

**参数**：
- `location`（必需）：城市名称，如"北京"、"上海"、"Tokyo"
- `date`（可选）：查询日期，格式 YYYY-MM-DD
- `daysOffset`（可选）：相对今天的天数偏移，0=今天，1=明天，最大16

##### WebSearchTool（网络搜索工具）

使用 DuckDuckGo 搜索网络：

```python
result = await tool_registry.execute(
    "web_search",
    {"query": "Python 最新版本", "max_results": 5}
)
```

##### WebFetchTool（网页获取工具）

从 URL 获取并提取可读内容：

```python
result = await tool_registry.execute(
    "web_fetch",
    {"url": "https://example.com", "extractMode": "markdown"}
)
```

#### ToolRegistry

全局工具注册表，管理所有工具的注册和执行：

```python
from app.ai.tools import tool_registry

# 检查工具是否存在
if tool_registry.has("get_weather"):
    # 执行工具
    result = await tool_registry.execute("get_weather", {"location": "北京"})

# 获取所有工具名称
names = tool_registry.tool_names

# 获取工具定义（OpenAI 格式）
definitions = tool_registry.tool_definitions
```

#### ToolSetFactory

工具集合工厂，用于创建 Agent 的工具集：

```python
from app.ai.tools import tool_set_factory

# 从工具名称列表创建 ToolSet
tool_set = tool_set_factory.create(["web_search", "web_fetch"])

# 创建包含所有工具的 ToolSet
all_tools = tool_set_factory.create_all()
```

### 4. Context（上下文构建）

#### ContextBuilder

用于构建 Agent 的系统提示词：

```python
class ContextBuilder(ABC):
    @abstractmethod
    def build_system_prompt(self) -> str:
        """构建系统提示词"""
        pass

    def build_messages(
        self,
        messages: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """构建完整的消息列表（包含系统提示词）"""
        pass
```

每个 Agent 可以自定义其 `ContextBuilder` 来设置特定的行为和风格。

### 5. Schema（数据模型）

#### AgentMessage

基础消息类型：

```python
@dataclass
class AgentMessage:
    role: Literal["system", "assistant", "user", "tool"]
    content: str = ""
```

#### AgentResponse

Agent 的响应类型，支持文本和工具调用：

```python
@dataclass
class AgentResponse(AgentMessage):
    type: Literal["text", "tool_calls", "finish"] = "text"
    tool_calls: list[ToolCall] = field(default_factory=list)
```

#### ToolCall

工具调用表示：

```python
@dataclass
class ToolCall:
    id: str
    name: str
    arguments: dict[str, Any]
```

#### ToolResult

工具执行结果：

```python
@dataclass
class ToolResult(AgentMessage):
    tool_call_id: str = ""
    name: str = ""
```

## 使用示例

### 基本对话

```python
from app.ai.agents.registry import agent_registry
from app.ai.llm.openai_llm import openai_llm

async def chat_example():
    # 获取 Agent
    agent = agent_registry.get_agent("chat")

    # 准备消息
    messages = [
        {"role": "user", "content": "搜索最新的 Python 版本"}
    ]

    # 进行对话
    async for response in agent.chat(messages, openai_llm):
        if response.type == "text":
            print(response.content, end="", flush=True)
        elif response.type == "tool_calls":
            # Agent 请求调用工具
            for tool_call in response.tool_calls:
                print(f"\n[调用工具: {tool_call.name}]")
                print(f"参数: {tool_call.arguments}")
```

### 自定义 Agent

```python
from app.ai.agents.base import BaseAgent
from app.ai import context
from app.ai.tools import tool_set_factory

class MyAgent(BaseAgent):
    @property
    def name(self) -> str:
        return "my_agent"

    @property
    def description(self) -> str:
        return "我的自定义 Agent"

    def __init__(self):
        # 配置工具
        self.tool_set = tool_set_factory.create(["web_search", "get_weather"])
        self.context_builder = self.ContextBuilder()

    class ContextBuilder(context.ContextBuilder):
        def build_system_prompt(self) -> str:
            return '''你是一个专业的助手，擅长搜索信息和查询天气。'''
```

### 自定义工具

```python
from app.ai.tools.base import Tool

class MyTool(Tool):
    @property
    def name(self) -> str:
        return "my_tool"

    @property
    def description(self) -> str:
        return "我的自定义工具"

    @property
    def parameters(self) -> dict:
        return {
            "type": "object",
            "properties": {
                "input": {
                    "type": "string",
                    "description": "输入参数"
                }
            },
            "required": ["input"]
        }

    async def execute(self, input: str, **kwargs) -> str:
        # 实现工具逻辑
        return f"处理结果: {input}"

# 注册工具
from app.ai.tools.registry import tool_registry
tool_registry.register(MyTool())
```

## 配置

AI 模块的配置在 `app/core/config.py` 中：

```python
# OpenAI 配置
OPENAI_API_KEY: str = "your-api-key"
OPENAI_BASE_URL: str = "https://api.openai.com/v1"
OPENAI_MODEL: str = "gpt-4"
OPENAI_TIMEOUT: float = 60.0
```

## 注意事项

1. **异步操作**：所有 AI 相关操作都是异步的，需要使用 `async/await`
2. **流式响应**：LLM 响应是流式的，需要使用 `async for` 迭代处理
3. **工具执行**：工具执行由 `ToolRegistry` 统一管理，Agent 不直接执行工具
4. **错误处理**：工具执行失败会返回错误信息，需要适当处理

## 扩展

### 添加新的 Agent

1. 在 `app/ai/agents/` 下创建新的 Agent 类
2. 继承 `BaseAgent` 并实现必需的属性和方法
3. 在 `app/ai/agents/registry.py` 中注册

### 添加新的工具

1. 在 `app/ai/tools/` 下创建新的工具类
2. 继承 `Tool` 并实现必需的属性和方法
3. 在 `app/ai/tools/__init__.py` 中注册

### 添加新的 LLM 实现

1. 在 `app/ai/llm/` 下创建新的 LLM 类
2. 继承 `BaseLLM` 并实现 `chat` 方法
3. 创建全局实例供使用
