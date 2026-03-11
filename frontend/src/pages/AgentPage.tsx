import { Link } from 'react-router-dom';
import { ArrowLeft, Plus, Bot, Pencil, Trash2 } from 'lucide-react';

const HARD_CODED_AGENTS = [
  {
    id: '1',
    name: '代码助手',
    description: '专注于编程和技术问题的 AI 助手',
    model: 'GPT-4',
    status: 'active',
  },
  {
    id: '2',
    name: '写作顾问',
    description: '帮助撰写和优化各类文本内容',
    model: 'Claude 3.5 Sonnet',
    status: 'active',
  },
  {
    id: '3',
    name: '数据分析',
    description: '处理和分析数据，提供可视化建议',
    model: 'Agent Model V1.0',
    status: 'inactive',
  },
];

export default function AgentPage() {
  return (
    <div className="min-h-screen bg-semantic-secondary">
      {/* 顶部导航栏 */}
      <header className="bg-semantic-primary border-b border-semantic-border">
        <div className="max-w-6xl mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Link
              to="/"
              className="p-2 hover:bg-semantic-tertiary active:bg-gray-200 rounded-lg transition-all cursor-pointer"
              title="返回聊天"
            >
              <ArrowLeft size={20} className="text-secondary" />
            </Link>
            <h1 className="text-xl font-semibold text-primary">Agent 管理</h1>
          </div>
          <button className="flex items-center gap-2 px-4 py-2 bg-primary-600 hover:bg-primary-700 active:bg-primary-800 text-white rounded-lg transition-all cursor-pointer">
            <Plus size={18} />
            <span className="text-sm font-medium">创建 Agent</span>
          </button>
        </div>
      </header>

      {/* Agent 列表 */}
      <div className="max-w-6xl mx-auto px-4 py-8">
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {HARD_CODED_AGENTS.map((agent) => (
            <div
              key={agent.id}
              className="bg-semantic-primary rounded-xl border border-semantic-border p-6 hover:shadow-md transition-all cursor-pointer"
            >
              {/* Agent 头部 */}
              <div className="flex items-start justify-between mb-4">
                <div className="flex items-center gap-3">
                  <div className="w-12 h-12 bg-gradient-to-br from-primary-400 to-primary-600 rounded-lg flex items-center justify-center">
                    <Bot size={24} className="text-white" />
                  </div>
                  <div>
                    <h3 className="text-lg font-semibold text-primary">{agent.name}</h3>
                    <span className={`inline-block mt-1 px-2 py-0.5 text-xs font-medium rounded-full ${
                      agent.status === 'active'
                        ? 'bg-primary-50 text-primary-700'
                        : 'bg-gray-100 text-gray-600'
                    }`}>
                      {agent.status === 'active' ? '运行中' : '已停用'}
                    </span>
                  </div>
                </div>
                <div className="flex gap-1">
                  <button className="p-1.5 hover:bg-semantic-tertiary active:bg-gray-200 rounded-lg transition-all cursor-pointer">
                    <Pencil size={16} className="text-secondary" />
                  </button>
                  <button className="p-1.5 hover:bg-semantic-tertiary active:bg-gray-200 rounded-lg transition-all cursor-pointer">
                    <Trash2 size={16} className="text-secondary" />
                  </button>
                </div>
              </div>

              {/* Agent 描述 */}
              <p className="text-sm text-secondary mb-4">{agent.description}</p>

              {/* 模型信息 */}
              <div className="flex items-center justify-between pt-4 border-t border-semantic-border">
                <span className="text-xs text-tertiary">模型</span>
                <span className="text-sm font-medium text-primary">{agent.model}</span>
              </div>
            </div>
          ))}

          {/* 添加新 Agent 卡片 */}
          <button className="bg-semantic-primary rounded-xl border-2 border-dashed border-semantic-border p-6 hover:border-primary-400 hover:bg-primary-50/50 transition-all cursor-pointer flex flex-col items-center justify-center min-h-[200px]">
            <div className="w-12 h-12 bg-semantic-tertiary hover:bg-primary-100 rounded-lg flex items-center justify-center transition-all">
              <Plus size={24} className="text-tertiary hover:text-primary-600" />
            </div>
            <span className="mt-3 text-sm font-medium text-secondary hover:text-primary-700 transition-all">
              创建新 Agent
            </span>
          </button>
        </div>
      </div>
    </div>
  );
}
