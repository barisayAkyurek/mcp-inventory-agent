from contextlib import closing
from server.database import get_connection


def check_stock(product_id: int) -> dict:
    """Belirtilen ürünün stok durumunu kontrol eder."""
    with closing(get_connection()) as conn:
        product = conn.execute(
            "SELECT * FROM products WHERE id = ?",
            (product_id,)
        ).fetchone()

        if product is None:
            raise ValueError("Ürün bulunamadı.")

        result = dict(product)

        if result["stock"] == 0:
            result["stock_status"] = "out_of_stock"
        elif result["stock"] <= result["min_stock"]:
            result["stock_status"] = "critical"
        else:
            result["stock_status"] = "sufficient"

        return result


def get_critical_stock() -> list[dict]:
    """Kritik seviyedeki ürünleri listeler."""
    with closing(get_connection()) as conn:
        rows = conn.execute("""
            SELECT * FROM products
            WHERE stock <= min_stock
            ORDER BY stock ASC
        """).fetchall()

        return [dict(row) for row in rows]