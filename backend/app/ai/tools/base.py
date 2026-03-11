"""Agent 工具基类"""

from abc import ABC, abstractmethod
from typing import Any
from app.application.schema.message import ToolExecutionMessage


class Tool(ABC):
    """Agent 工具抽象基类

    工具是 Agent 与环境交互的能力，如读取文件、执行命令等

    所有工具必须继承此类并实现必要的属性和方法
    """

    # 类型映射表，用于 JSON Schema 验证
    _TYPE_MAP = {
        "string": str,
        "integer": int,
        "number": (int, float),
        "boolean": bool,
        "array": list,
        "object": dict,
    }

    @property
    @abstractmethod
    def name(self) -> str:
        """工具名称（用于函数调用）"""
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """工具描述（说明工具的功能）"""
        pass

    @property
    @abstractmethod
    def parameters(self) -> dict[str, Any]:
        """工具参数的 JSON Schema"""
        pass

    def validate_params(self, params: dict[str, Any]) -> list[str]:
        """验证工具参数

        根据 JSON Schema 验证参数是否符合要求

        Args:
            params: 参数字典

        Returns:
            错误列表，空列表表示验证通过
        """
        schema = self.parameters or {}
        # 处理不同类型的 schema
        schema_type = schema.get("type", "object")

        if schema_type == "object":
            # 验证对象类型
            return self._validate(params, {**schema, "type": "object"}, "")
        else:
            # 其他类型暂不支持
            return [f"Schema must be object type, got {schema_type!r}"]

    def _validate(self, val: Any, schema: dict[str, Any], path: str) -> list[str]:
        """递归验证参数

        Args:
            val: 要验证的值
            schema: JSON Schema
            path: 参数路径（用于错误消息）

        Returns:
            错误列表
        """
        t, label = schema.get("type"), path or "parameter"
        errors = []

        # 类型验证
        if t in self._TYPE_MAP and not isinstance(val, self._TYPE_MAP[t]):
            errors.append(f"{label} should be {t}")
            return errors

        # 枚举值验证
        if "enum" in schema and val not in schema["enum"]:
            errors.append(f"{label} must be one of {schema['enum']}")

        # 数值范围验证
        if t in ("integer", "number"):
            if "minimum" in schema and val < schema["minimum"]:
                errors.append(f"{label} must be >= {schema['minimum']}")
            if "maximum" in schema and val > schema["maximum"]:
                errors.append(f"{label} must be <= {schema['maximum']}")

        # 字符串长度验证
        if t == "string":
            if "minLength" in schema and len(val) < schema["minLength"]:
                errors.append(f"{label} must be at least {schema['minLength']} chars")
            if "maxLength" in schema and len(val) > schema["maxLength"]:
                errors.append(f"{label} must be at most {schema['maxLength']} chars")

        # 对象属性验证
        if t == "object":
            props = schema.get("properties", {})
            # 检查必需字段
            required = schema.get("required", [])
            for key in required:
                if key not in val:
                    errors.append(f"missing required {path + '.' + key if path else key}")
            # 递归验证每个属性
            for k, v in val.items():
                if k in props:
                    errors.extend(self._validate(v, props[k], path + '.' + k if path else k))

        # 数组元素验证
        if t == "array" and "items" in schema:
            for i, item in enumerate(val):
                errors.extend(self._validate(item, schema["items"], f"{path}[{i}]" if path else f"[{i}]"))

        return errors

    def to_schema(self) -> dict[str, Any]:
        """转换为 OpenAI 函数 Schema 格式

        Returns:
            OpenAI 函数格式的工具定义
        """
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters,
            }
        }


    @abstractmethod
    async def execute(self, execution_message: ToolExecutionMessage, **kwargs: Any) -> str:
        """执行工具

        Args:
            execution_message: 包含上下文的工具执行消息
            **kwargs: 工具特定参数

        Returns:
            工具执行结果的字符串表示
        """
        pass
