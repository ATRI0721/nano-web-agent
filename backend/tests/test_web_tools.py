"""Test web tools: WebSearchTool and WebFetchTool"""
import asyncio
import sys
sys.path.insert(0, '.')

from app.ai.tools.web import WebSearchTool, WebFetchTool


async def test_web_search():
    """Test WebSearchTool"""
    print("=" * 50)
    print("Testing WebSearchTool")
    print("=" * 50)

    tool = WebSearchTool(max_results=3)
    result = await tool.execute(query="Python async await tutorial")

    print(result)
    print()


async def test_web_fetch():
    """Test WebFetchTool"""
    print("=" * 50)
    print("Testing WebFetchTool")
    print("=" * 50)

    tool = WebFetchTool(max_chars=2000)

    # Test with a simple website
    test_url = "https://example.com"
    result = await tool.execute(url=test_url, extractMode="markdown")

    import json
    data = json.loads(result)
    print(f"URL: {data.get('url')}")
    print(f"Status: {data.get('status')}")
    print(f"Extractor: {data.get('extractor')}")
    print(f"Length: {data.get('length')}")
    print(f"Truncated: {data.get('truncated')}")
    print("\n--- Content ---")
    print(data.get('text', ''))
    print()


async def test_web_fetch_json():
    """Test WebFetchTool with JSON API"""
    print("=" * 50)
    print("Testing WebFetchTool with JSON API")
    print("=" * 50)

    tool = WebFetchTool()
    test_url = "https://httpbin.org/json"
    result = await tool.execute(url=test_url)

    import json
    data = json.loads(result)
    print(f"URL: {data.get('url')}")
    print(f"Status: {data.get('status')}")
    print(f"Extractor: {data.get('extractor')}")
    print("\n--- Content ---")
    print(data.get('text', '')[:500])
    print()


async def main():
    """Run all tests"""
    print("\n" + "=" * 50)
    print("WEB TOOLS TEST SUITE")
    print("=" * 50 + "\n")

    await test_web_search()
    await test_web_fetch()
    await test_web_fetch_json()

    print("=" * 50)
    print("ALL TESTS COMPLETED")
    print("=" * 50)


if __name__ == "__main__":
    asyncio.run(main())
