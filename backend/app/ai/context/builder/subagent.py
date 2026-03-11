from app.ai.context.builder.base import ContextBuilder


class SubAgentContextBuilder(ContextBuilder):
    def __init__(self):
        provider_names = ['history', 'attachment', 'subagent_result']
        provider_configs = {
            "history": {},
            "attachment": {},
            "subagent_result": {}
        }
        super().__init__(provider_names, provider_configs)

    @property
    def name(self) -> str:
        return 'subagent'

    @property
    def description(self) -> str:
        return '子代理上下文构建器，支持对话历史、附件和子代理结果'