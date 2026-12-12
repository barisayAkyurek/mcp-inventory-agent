import json
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest

from contextlib import closing

from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from agent.agent import run_agent, MAX_ITERATIONS
from agent.state import AgentState

ROOT = Path(__file__).resolve().parents[1]

PLAN = {
    "product_id": 1,
    "supplier_id": 1,
    "quantity": 2,
    "budget": 50000,
    "max_delivery_days": 5
}


def tool_call(name, arguments):
    raw = json.dumps(arguments)

    call = SimpleNamespace(
        id=f"call_{name}",
        function=SimpleNamespace(
            name=name,
            arguments=raw
        )
    )

    return SimpleNamespace(
        tool_calls=[call],
        content=None,
        model_dump=lambda **kwargs: {
            "role": "assistant",
            "tool_calls": [{
                "id": call.id,
                "type": "function",
                "function": {
                    "name": name,
                    "arguments": raw
                }
            }]
        }
    )


def text_response(text):
    return SimpleNamespace(
        tool_calls=[],
        content=text,
        model_dump=lambda **kwargs: {
            "role": "assistant",
            "content": text
        }
    )


class TestAgent(unittest.IsolatedAsyncioTestCase):

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

        shutil.copytree(
            ROOT / "server",
            self.root / "server",
            ignore=shutil.ignore_patterns("__pycache__")
        )

        subprocess.run(
            [sys.executable, "-m", "server.seed_data"],
            cwd=self.root,
            check=True,
            capture_output=True
        )

        path_patch = patch(
            "agent.mcp_client.PROJECT_ROOT",
            self.root
        )

        path_patch.start()
        self.addCleanup(path_patch.stop)

        self.llm = AsyncMock()

        llm_patch = patch(
            "agent.agent.ask_llm",
            self.llm
        )

        llm_patch.start()
        self.addCleanup(llm_patch.stop)

        self.state = AgentState()

    def order_count(self):
        with closing(sqlite3.connect(
            self.root / "data" / "inventory.db"
        )) as conn:
            return conn.execute(
                "SELECT COUNT(*) FROM orders"
            ).fetchone()[0]

    async def prepare_order(self):

        self.llm.side_effect = [
            tool_call("search_products", {"query": "Laptop"}),
            tool_call("get_supplier_offers", {"product_id": 1}),
            tool_call("validate_order_plan", PLAN)
        ]

        await run_agent(
            "2 laptop siparisi planla, 50000 TL, 5 gun",
            self.state
        )

        self.assertEqual(
            self.state.task_status,
            "awaiting_approval"
        )

        self.assertEqual(self.order_count(), 0)

    async def test_no_tool(self):

        self.llm.return_value = text_response("Merhaba!")

        self.assertEqual(
            await run_agent("Merhaba", self.state),
            "Merhaba!"
        )

        self.assertEqual(len(self.state.tool_history), 0)

    async def test_context(self):

        self.llm.side_effect = [
            tool_call("search_products", {"query": "Laptop"}),
            text_response("Laptop stok: 3"),
            tool_call("get_supplier_offers", {"product_id": 1}),
            text_response("TeknoMarket ve GlobalTech")
        ]

        await run_agent("Laptop stogu?", self.state)
        await run_agent("Bu urunun tedarikcileri?", self.state)

        self.assertEqual(self.state.turn_count, 2)
        self.assertEqual(len(self.state.tool_history), 2)

        self.assertTrue(any(
            msg.get("content") == "Laptop stok: 3"
            for msg in self.state.messages
        ))

    async def test_invalid_tool_arguments(self):

        self.llm.side_effect = [
            tool_call("check_stock", {"product_id": "hatali"}),
            tool_call("check_stock", {"product_id": 999}),
            text_response("Urun bulunamadi.")
        ]

        await run_agent("Gecersiz urun", self.state)

        self.assertEqual(len(self.state.errors), 2)

    async def test_approval_and_duplicate(self):

        await self.prepare_order()
        await run_agent("ONAYLA", self.state)

        self.assertEqual(self.order_count(), 1)
        self.assertIsNone(self.state.pending_order)

        await run_agent("ONAYLA", self.state)

        self.assertEqual(self.order_count(), 1)

    async def test_cancel_order(self):

        await self.prepare_order()
        await run_agent("IPTAL", self.state)

        self.assertEqual(self.state.task_status, "cancelled")
        self.assertEqual(self.order_count(), 0)
        self.assertIsNone(self.state.pending_order)

    async def test_model_cannot_create_order(self):

        self.llm.side_effect = [
            tool_call(
                "create_order",
                {**PLAN, "confirmed": True}
            ),
            text_response("Siparis olusturulamadi.")
        ]

        await run_agent("Onaysiz siparis ver", self.state)

        self.assertEqual(self.order_count(), 0)

        self.assertTrue(
            self.state.tool_history[0]["result"]["isError"]
        )

    async def test_iteration_limit(self):

        self.llm.return_value = tool_call(
            "check_stock",
            {"product_id": 1}
        )

        await run_agent("Stok kontrol et", self.state)

        self.assertEqual(
            self.state.task_status,
            "iteration_limit"
        )

        self.assertEqual(
            self.state.iteration_count,
            MAX_ITERATIONS
        )

    async def test_api_error(self):

        self.llm.side_effect = TimeoutError()

        await run_agent("Stok kontrol et", self.state)

        self.assertEqual(self.state.task_status, "error")
        self.assertEqual(len(self.state.errors), 1)