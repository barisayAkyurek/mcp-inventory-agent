import asyncio
import json

from agent.mcp_client import connect_mcp


async def discover_tools(session):
    result = await session.list_tools()

    tools = [
        {
            "name": tool.name,
            "description": tool.description or "",
            "parameters": tool.inputSchema,
        }
        for tool in result.tools
    ]

    return tools


async def main():
    async with connect_mcp() as session:
        tools = await discover_tools(session)

        print(f"Kesfedilen arac sayisi: {len(tools)}")
        print(json.dumps(tools, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    asyncio.run(main())