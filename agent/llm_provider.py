import asyncio
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import AsyncOpenAI

PROJECT_ROOT = Path(__file__).resolve().parents[1]

load_dotenv(PROJECT_ROOT / ".env")


async def ask_llm(messages, tools=None):
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY bulunamadi.")

    request = {
        "model": os.getenv("LLM_MODEL", "gemini-3.1-flash-lite"),
        "messages": messages,
    }

    if tools:
        request["tools"] = [
            {"type": "function", "function": tool}
            for tool in tools
        ]
        request["tool_choice"] = "auto"

    async with AsyncOpenAI(
        api_key=api_key,
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
    ) as client:

        response = await client.chat.completions.create(
            **request
        )

    return response.choices[0].message


async def main():
    messages = [
        {
            "role": "user",
            "content": "Stok yönetim ajanının görevini Türkçe tek cümleyle açıkla."
        }
    ]

    response = await ask_llm(messages)
    print(response.content)


if __name__ == "__main__":
    asyncio.run(main())