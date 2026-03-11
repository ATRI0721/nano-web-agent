"""上下文提供者基类"""

from abc import ABC, abstractmethod
import json
from typing import Any

from app.ai.context.base import Context
from app.application.schema.message import AgentTaskMessage


class ContextProvider(ABC):
    """上下文提供者抽象基类

    上下文提供者负责为 Agent 构建和丰富上下文信息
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
        """提供者名称"""
        ...

    @property
    @abstractmethod
    def description(self) -> str:
        """提供者描述"""
        ...

    @property
    @abstractmethod
    def parameters(self) -> dict[str, Any]:
        """参数架构（JSON Schema）"""
        ...

    @property
    def info(self) -> dict[str, Any]:
        """获取提供者信息

        Returns:
            包含名称、描述和参数的字典
        """
        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.parameters,
        }

    def validate_params(self, params: dict[str, Any]) -> list[str]:
        """验证提供者参数

        根据 JSON Schema 验证参数是否符合要求

        Args:
            params: 参数字典

        Returns:
            错误列表，空列表表示验证通过
        """
        schema = self.parameters or {}
        if schema.get("type", "object") != "object":
            return [f"Schema must be object type, got {schema.get('type')!r}"]
        return self._validate(params, {**schema, "type": "object"}, "")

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
            for k in schema.get("required", []):
                if k not in val:
                    errors.append(f"missing required {path + '.' + k if path else k}")
            # 递归验证每个属性
            for k, v in val.items():
                if k in props:
                    errors.extend(self._validate(v, props[k], path + '.' + k if path else k))

        # 数组元素验证
        if t == "array" and "items" in schema:
            for i, item in enumerate(val):
                errors.extend(self._validate(item, schema["items"], f"{path}[{i}]" if path else f"[{i}]"))

        return errors

    @abstractmethod
    async def provide(self, context: Context, request: AgentTaskMessage) -> Context:
        """提供上下文

        输入当前的 context 和请求信息，处理后返回处理后的 context

        Args:
            context: 当前上下文
            request: Agent 任务消息

        Returns:
            处理后的上下文
        """
        pass