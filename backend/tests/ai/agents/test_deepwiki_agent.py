"""
测试脚本：查看 DeepWiki MCP 工具详情
这个脚本会连接到 DeepWiki MCP 服务器并获取所有可用工具的详细信息
"""

import asyncio
import json
import logging
from mcp.client.session import ClientSession
from mcp.client.streamable_http import streamablehttp_client

# 设置日志
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)


async def inspect_deepwiki_tools():
    """检查 DeepWiki MCP 提供的工具"""
    deepwiki_url = "https://mcp.deepwiki.com/mcp"

    logger.info(f"🔍 连接到 DeepWiki MCP 服务器: {deepwiki_url}")

    try:
        # 创建客户端上下文
        client_context = streamablehttp_client(deepwiki_url)
        read_stream, write_stream, _ = await client_context.__aenter__()

        # 创建会话
        session = ClientSession(read_stream, write_stream)
        await session.__aenter__()

        # 初始化会话
        logger.info("📡 初始化会话...")
        await session.initialize()
        logger.info("✅ 会话初始化成功")

        # 获取工具列表
        logger.info("\n📋 获取工具列表...")
        response = await session.list_tools()

        if response and hasattr(response, 'tools') and response.tools:
            tools = response.tools
            logger.info(f"✅ 找到 {len(tools)} 个工具\n")

            # 打印每个工具的详细信息
            for i, tool in enumerate(tools, 1):
                logger.info(f"{'='*60}")
                logger.info(f"工具 {i}: {tool.name}")
                logger.info(f"{'='*60}")
                logger.info(f"描述: {tool.description}")
                logger.info(f"")

                # 打印输入模式（参数）
                if hasattr(tool, 'inputSchema') and tool.inputSchema:
                    logger.info("参数:")
                    logger.info(json.dumps(tool.inputSchema, indent=2, ensure_ascii=False))
                else:
                    logger.info("参数: 无")

                logger.info("")

        else:
            logger.error("❌ 未能获取工具列表")

        # 清理资源
        await session.__aexit__(None, None, None)
        await client_context.__aexit__(None, None, None)

        logger.info("\n✅ 测试完成")

    except Exception as e:
        logger.error(f"❌ 错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(inspect_deepwiki_tools())
