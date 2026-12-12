import asyncio
import sys
from contextlib import asynccontextmanager
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

PROJECT_ROOT = Path(__file__).resolve().parents[1]


@asynccontextmanager
async def connect_mcp():
    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "server.mcp_server"],
        cwd=str(PROJECT_ROOT),
    )

    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            yield session


async def main():
    async with connect_mcp() as session:
        result = await session.list_tools()

        print(f"Kesfedilen arac sayisi: {len(result.tools)}")

        for tool in result.tools:
            print(f"- {tool.name}")

        stock = await session.call_tool(
            "check_stock",
            arguments={"product_id": 1},
        )

        if stock.isError:
            raise RuntimeError(str(stock.content))

        print("\nStok sorgusu sonucu:")

        for item in stock.content:
            if item.type == "text":
                print(item.text)


if __name__ == "__main__":
    asyncio.run(main())