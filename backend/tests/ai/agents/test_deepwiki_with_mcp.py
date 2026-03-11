"""
Complete DeepWiki Agent Test with MCP Initialization

This script:
1. Initializes the MCP manager
2. Connects to DeepWiki MCP server
3. Registers DeepWiki tools
4. Tests DeepWikiAgent functionality
"""

import asyncio
from app.ai.tools.mcp.manager import mcp_manager
from app.ai.tools import tool_registry
from app.ai.agents.deepwiki import DeepWikiAgent


async def test_with_mcp_initialization():
    """Test DeepWiki tools with MCP initialization"""
    print("=" * 70)
    print("Testing DeepWiki Agent with MCP Initialization")
    print("=" * 70)

    # Step 1: Initialize MCP manager
    print("\n[1/4] Initializing MCP manager...")
    try:
        await mcp_manager.initialize()
        print(f"     Connected to {mcp_manager.server_count} MCP server(s)")
        print(f"     Discovered {mcp_manager.tool_count} tools")
    except Exception as e:
        print(f"     [ERROR] Failed to initialize MCP manager: {e}")
        return

    # Step 2: Register MCP tools to registry
    print("\n[2/4] Registering MCP tools to tool registry...")
    try:
        registered_count = await mcp_manager.register_to_registry(tool_registry)
        print(f"     Registered {registered_count} MCP tools")
    except Exception as e:
        print(f"     [ERROR] Failed to register tools: {e}")
        return

    # Step 3: Check if DeepWiki tools are available
    print("\n[3/4] Checking DeepWiki tools availability...")
    deepwiki_tools = [
        "deepwiki-read_wiki_structure",
        "deepwiki-read_wiki_contents",
        "deepwiki-ask_question"
    ]

    available_tools = []
    for tool_name in deepwiki_tools:
        tool = tool_registry.get(tool_name)
        if tool:
            print(f"     [OK] Tool '{tool_name}' is available")
            available_tools.append(tool_name)
        else:
            print(f"     [FAIL] Tool '{tool_name}' is NOT available")

    if not available_tools:
        print("\n     [ERROR] No DeepWiki tools available. Cannot continue.")
        await mcp_manager.close()
        return

    # Step 4: Test DeepWikiAgent
    print("\n[4/4] Testing DeepWikiAgent...")
    agent = DeepWikiAgent()
    print(f"     Agent name: {agent.name}")
    print(f"     Agent tools: {', '.join(agent.tool_names)}")

    # Test a tool call
    print("\n     Testing tool call: read_wiki_structure for facebook/react")
    try:
        tool = tool_registry.get("deepwiki-read_wiki_structure")
        if tool:
            result = await tool.execute(repoName="facebook/react")
            print(f"     Result preview (first 500 chars):")
            print(f"     {str(result)[:500]}...")
        else:
            print(f"     [ERROR] Tool not found")
    except Exception as e:
        print(f"     [ERROR] Tool call failed: {e}")

    # Cleanup
    print("\n" + "=" * 70)
    print("Closing MCP connections...")
    await mcp_manager.close()
    print("Done!")
    print("=" * 70)


async def test_without_mcp():
    """Test DeepWikiAgent without MCP (just agent structure)"""
    print("=" * 70)
    print("Testing DeepWikiAgent Structure (without MCP)")
    print("=" * 70)

    agent = DeepWikiAgent()

    print(f"\nAgent Information:")
    print(f"  Name: {agent.name}")
    print(f"  Description: {agent.description[:100]}...")
    print(f"  Tool Names: {', '.join(agent.tool_names)}")
    print(f"  System Prompt Length: {len(agent.system_prompt)} characters")

    print(f"\nExpected Tools:")
    for tool_name in agent.tool_names:
        print(f"  - {tool_name}")

    print("\n" + "=" * 70)
    print("Agent structure test completed!")
    print("=" * 70)


async def main():
    """Run all tests"""
    print("\n" + "=" * 70)
    print(" DeepWiki Agent Complete Test Suite")
    print("=" * 70 + "\n")

    # Test 1: Agent structure (no network required)
    await test_without_mcp()

    print("\n")

    # Test 2: Full integration (requires network)
    await test_with_mcp_initialization()


if __name__ == "__main__":
    asyncio.run(main())
