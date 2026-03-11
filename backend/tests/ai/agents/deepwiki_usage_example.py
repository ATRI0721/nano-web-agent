"""
DeepWiki Agent Usage Example

This script demonstrates how to use the DeepWikiAgent to analyze GitHub repositories.
"""

import asyncio
from app.ai.agents.deepwiki import DeepWikiAgent
from app.ai.tools import tool_registry


async def example_1_check_tools():
    """Example 1: Check if DeepWiki tools are available"""
    print("=" * 70)
    print("Example 1: Checking DeepWiki Tools Availability")
    print("=" * 70)

    tools = [
        "deepwiki-read_wiki_structure",
        "deepwiki-read_wiki_contents",
        "deepwiki-ask_question"
    ]

    for tool_name in tools:
        tool = tool_registry.get(tool_name)
        if tool:
            print(f"[OK] Tool '{tool_name}' is available")
        else:
            print(f"[FAIL] Tool '{tool_name}' is NOT available")

    print()


async def example_2_read_wiki_structure():
    """Example 2: Read wiki structure of a repository"""
    print("=" * 70)
    print("Example 2: Reading Wiki Structure of facebook/react")
    print("=" * 70)

    tool = tool_registry.get("deepwiki-read_wiki_structure")
    if not tool:
        print("[ERROR] Tool not available. Make sure MCP server is connected.")
        return

    try:
        result = await tool.execute(repoName="facebook/react")
        print(f"Result:\n{result}")
    except Exception as e:
        print(f"[ERROR] {e}")

    print()


async def example_3_ask_question():
    """Example 3: Ask a question about a repository"""
    print("=" * 70)
    print("Example 3: Asking 'What is React?' about facebook/react")
    print("=" * 70)

    tool = tool_registry.get("deepwiki-ask_question")
    if not tool:
        print("[ERROR] Tool not available. Make sure MCP server is connected.")
        return

    try:
        result = await tool.execute(
            repoName="facebook/react",
            question="What is React and what are its main features?"
        )
        print(f"Result:\n{result}")
    except Exception as e:
        print(f"[ERROR] {e}")

    print()


async def example_4_compare_repos():
    """Example 4: Compare multiple repositories"""
    print("=" * 70)
    print("Example 4: Comparing facebook/react and vuejs/core")
    print("=" * 70)

    tool = tool_registry.get("deepwiki-ask_question")
    if not tool:
        print("[ERROR] Tool not available. Make sure MCP server is connected.")
        return

    try:
        result = await tool.execute(
            repoName=["facebook/react", "vuejs/core"],
            question="What are the key differences between React and Vue?"
        )
        print(f"Result:\n{result}")
    except Exception as e:
        print(f"[ERROR] {e}")

    print()


async def example_5_agent_info():
    """Example 5: Display DeepWikiAgent information"""
    print("=" * 70)
    print("Example 5: DeepWikiAgent Information")
    print("=" * 70)

    agent = DeepWikiAgent()

    print(f"Name: {agent.name}")
    print(f"Description: {agent.description}")
    print(f"Tools: {', '.join(agent.tool_names)}")
    print(f"System Prompt Length: {len(agent.system_prompt)} characters")

    print()


async def main():
    """Run all examples"""
    print("\n" + "=" * 70)
    print(" DeepWiki Agent Usage Examples")
    print("=" * 70 + "\n")

    # Example 5: Agent info (no network required)
    await example_5_agent_info()

    # Example 1: Check tools
    await example_1_check_tools()

    # Examples 2-4 require network connection to DeepWiki MCP server
    print("Note: The following examples require network connection.")
    print("They will fail if the MCP server is not connected.\n")

    await example_2_read_wiki_structure()
    await example_3_ask_question()
    await example_4_compare_repos()

    print("=" * 70)
    print("All examples completed!")
    print("=" * 70)


if __name__ == "__main__":
    asyncio.run(main())
