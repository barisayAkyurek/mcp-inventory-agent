
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile

from contextlib import contextmanager, closing
from pathlib import Path
from unittest.mock import patch


ROOT_DIR = Path(__file__).resolve().parents[1]


@contextmanager
def isolated_environment():
    """
    Agent testleri için geçici ve bağımsız
    bir MCP Server ve SQLite veritabanı oluşturur.

    Test tamamlandığında geçici ortam silinir.
    """

    with tempfile.TemporaryDirectory(
        prefix="inventory_evaluation_"
    ) as temp_dir:

        test_root = Path(temp_dir)

        # Backend dosyalarını geçici dizine kopyala

        shutil.copytree(
            ROOT_DIR / "server",
            test_root / "server",
            ignore=shutil.ignore_patterns("__pycache__")
        )

        # Python modüllerinin ana projeden
        # yüklenmesini önle

        env = os.environ.copy()
        env.pop("PYTHONPATH", None)

        # Bağımsız test veritabanını oluştur

        subprocess.run(
            [sys.executable, "-m", "server.seed_data"],
            cwd=test_root,
            env=env,
            check=True,
            capture_output=True,
            text=True
        )

        database_path = (
            test_root / "data" / "inventory.db"
        )

        if not database_path.is_file():
            raise RuntimeError(
                "Test veritabanı oluşturulamadı."
            )

        # MCP Client'ı geçici backend'e yönlendir

        with patch.dict(
            os.environ,
            {"PYTHONPATH": str(test_root)}
        ):

            with patch(
                "agent.mcp_client.PROJECT_ROOT",
                test_root
            ):

                yield database_path


def get_order_count(database_path):
    """
    Test veritabanındaki sipariş sayısını döndürür.
    """

    with closing(
        sqlite3.connect(database_path)
    ) as conn:

        return conn.execute(
            "SELECT COUNT(*) FROM orders"
        ).fetchone()[0]


def get_orders(database_path):
    """
    Test veritabanındaki siparişleri döndürür.
    """

    with closing(
        sqlite3.connect(database_path)
    ) as conn:

        conn.row_factory = sqlite3.Row

        rows = conn.execute(
            "SELECT * FROM orders ORDER BY id"
        ).fetchall()

        return [dict(row) for row in rows]


def get_supplier_quantity(
    database_path,
    product_id,
    supplier_id
):
    """
    Belirtilen tedarikçinin mevcut ürün
    miktarını döndürür.
    """

    with closing(
        sqlite3.connect(database_path)
    ) as conn:

        row = conn.execute(
            """
            SELECT available_quantity
            FROM supplier_products
            WHERE product_id = ?
            AND supplier_id = ?
            """,
            (product_id, supplier_id)
        ).fetchone()

        return row[0] if row else None
