import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def check_mcp():
    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "server.mcp_server"]
    )

    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()

            print("MCP araclari:")
            for tool in tools.tools:
                print("-", tool.name)

            assert len(tools.tools) == 8

            result = await session.call_tool(
                "check_stock",
                arguments={"product_id": 1}
            )

            assert not result.isError
            print("Arac sonucu:", result.content)


def test_mcp_connection():
    asyncio.run(check_mcp())