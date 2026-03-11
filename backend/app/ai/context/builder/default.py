"""默认上下文构建器"""

from app.ai.context.builder.base import ContextBuilder


class DefaultContextBuilder(ContextBuilder):
    """默认上下文构建器
    """

    def __init__(self):
        """初始化默认上下文构建器"""
        provider_names = ['history', 'attachment']
        provider_configs = {
            "history": {},
            "attachment": {}
        }
        super().__init__(provider_names, provider_configs)

    @property
    def name(self) -> str:
        """构建器名称"""
        return 'default'

    @property
    def description(self) -> str:
        """构建器描述"""
        return '默认上下文构建器'