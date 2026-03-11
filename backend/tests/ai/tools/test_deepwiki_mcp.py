"""
Test script to diagnose deepwiki MCP server connection issues.
This script will attempt to connect to deepwiki and inspect the response.
"""

import asyncio
import logging
from mcp.client.session import ClientSession
from mcp.client.streamable_http import streamablehttp_client

# Set up logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)


async def test_deepwiki_connection():
    """Test connection to deepwiki MCP server."""
    deepwiki_url = "https://mcp.deepwiki.com/mcp"

    logger.info(f"Testing connection to deepwiki at {deepwiki_url}")

    try:
        # Create client context
        client_context = streamablehttp_client(deepwiki_url)
        read_stream, write_stream, _ = await client_context.__aenter__()

        # Create session
        session = ClientSession(read_stream, write_stream)
        await session.__aenter__()

        # Initialize session
        logger.info("Initializing session...")
        await session.initialize()
        logger.info("✓ Session initialized successfully")

        # Try to list tools
        logger.info("Attempting to list tools...")
        response = await session.list_tools()

        logger.info(f"✓ Got response: {type(response)}")
        logger.info(f"Response: {response}")

        # Inspect response structure
        if response is None:
            logger.error("❌ Response is None")
        elif not hasattr(response, 'tools'):
            logger.error(f"❌ Response has no 'tools' attribute. Attributes: {dir(response)}")
        else:
            tools = response.tools
            logger.info(f"Tools type: {type(tools)}")
            logger.info(f"Tools value: {tools}")

            if tools is None:
                logger.error("❌ Tools list is None")
            elif isinstance(tools, (list, tuple)):
                logger.info(f"✓ Found {len(tools)} tools")
                for i, tool in enumerate(tools):
                    logger.info(f"  Tool {i+1}: {tool}")
                    if hasattr(tool, 'name'):
                        logger.info(f"    - Name: {tool.name}")
                    if hasattr(tool, 'description'):
                        logger.info(f"    - Description: {tool.description}")
            else:
                logger.error(f"❌ Tools is not iterable, type: {type(tools)}")

        # Clean up
        await session.__aexit__(None, None, None)
        await client_context.__aexit__(None, None, None)

    except Exception as e:
        logger.error(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(test_deepwiki_connection())
