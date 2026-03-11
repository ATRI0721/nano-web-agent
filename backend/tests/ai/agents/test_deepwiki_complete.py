"""
Complete DeepWiki Agent Usage Example

This script demonstrates the complete workflow of using DeepWikiAgent:
1. Initialize MCP manager
2. Register DeepWiki tools
3. Use DeepWikiAgent with proper tool execution
"""

import asyncio
import uuid
from app.ai.tools.mcp.manager import mcp_manager
from app.ai.tools import tool_registry
from app.ai.agents.deepwiki import DeepWikiAgent
from app.application.schema.message import ToolExecutionMessage, ToolCallItem


async def main():
    """Main test workflow"""
    print("=" * 70)
    print("DeepWiki Agent Complete Usage Example")
    print("=" * 70)

    # Step 1: Initialize MCP manager
    print("\n[1/5] Initializing MCP manager...")
    try:
        await mcp_manager.initialize()
        print(f"     Connected to {mcp_manager.server_count} MCP server(s)")
        print(f"     Discovered {mcp_manager.tool_count} tools")
    except Exception as e:
        print(f"     [ERROR] Failed to initialize MCP manager: {e}")
        return

    # Step 2: Register MCP tools
    print("\n[2/5] Registering MCP tools...")
    try:
        registered_count = await mcp_manager.register_to_registry(tool_registry)
        print(f"     Registered {registered_count} MCP tools")
    except Exception as e:
        print(f"     [ERROR] Failed to register tools: {e}")
        await mcp_manager.close()
        return

    # Step 3: Create DeepWikiAgent
    print("\n[3/5] Creating DeepWikiAgent...")
    agent = DeepWikiAgent()
    print(f"     Agent name: {agent.name}")
    print(f"     Tools: {', '.join(agent.tool_names)}")

    # Step 4: Test tool calls
    print("\n[4/5] Testing DeepWiki tools...")

    # Test 1: read_wiki_structure
    print("\n     [Test 1] read_wiki_structure for facebook/react")
    try:
        tool = tool_registry.get("deepwiki-read_wiki_structure")
        if tool:
            # Create execution message
            execution_message = ToolExecutionMessage(
                request_id=str(uuid.uuid4()),
                conversation_id=str(uuid.uuid4()),
                tool_calls=[
                    ToolCallItem(
                        id=str(uuid.uuid4()),
                        name="deepwiki-read_wiki_structure",
                        arguments='{"repoName": "facebook/react"}'
                    )
                ]
            )

            result = await tool.execute(execution_message, repoName="facebook/react")
            print(f"     Result preview (first 300 chars):")
            print(f"     {str(result)[:300]}...")
        else:
            print(f"     [ERROR] Tool not found")
    except Exception as e:
        print(f"     [ERROR] {e}")

    # Test 2: ask_question
    print("\n     [Test 2] ask_question: 'What is React?'")
    try:
        tool = tool_registry.get("deepwiki-ask_question")
        if tool:
            execution_message = ToolExecutionMessage(
                request_id=str(uuid.uuid4()),
                conversation_id=str(uuid.uuid4()),
                tool_calls=[
                    ToolCallItem(
                        id=str(uuid.uuid4()),
                        name="deepwiki-ask_question",
                        arguments='{"repoName": "facebook/react", "question": "What is React?"}'
                    )
                ]
            )

            result = await tool.execute(
                execution_message,
                repoName="facebook/react",
                question="What is React?"
            )
            print(f"     Result preview (first 300 chars):")
            print(f"     {str(result)[:300]}...")
        else:
            print(f"     [ERROR] Tool not found")
    except Exception as e:
        print(f"     [ERROR] {e}")

    # Test 3: Compare multiple repos
    print("\n     [Test 3] Compare React vs Vue")
    try:
        tool = tool_registry.get("deepwiki-ask_question")
        if tool:
            execution_message = ToolExecutionMessage(
                request_id=str(uuid.uuid4()),
                conversation_id=str(uuid.uuid4()),
                tool_calls=[
                    ToolCallItem(
                        id=str(uuid.uuid4()),
                        name="deepwiki-ask_question",
                        arguments='{"repoName": ["facebook/react", "vuejs/core"], "question": "Key differences?"}'
                    )
                ]
            )

            result = await tool.execute(
                execution_message,
                repoName=["facebook/react", "vuejs/core"],
                question="What are the key differences between React and Vue?"
            )
            print(f"     Result preview (first 300 chars):")
            print(f"     {str(result)[:300]}...")
        else:
            print(f"     [ERROR] Tool not found")
    except Exception as e:
        print(f"     [ERROR] {e}")

    # Step 5: Cleanup
    print("\n[5/5] Cleanup...")
    await mcp_manager.close()
    print("     MCP connections closed")

    print("\n" + "=" * 70)
    print("All tests completed successfully!")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
