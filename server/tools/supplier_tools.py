from contextlib import closing
from server.database import get_connection


def get_supplier_offers(product_id: int) -> list[dict]:
    """Ürün için mevcut tedarikçi tekliflerini listeler."""
    with closing(get_connection()) as conn:
        product = conn.execute(
            "SELECT id FROM products WHERE id = ?",
            (product_id,)
        ).fetchone()

        if product is None:
            raise ValueError("Ürün bulunamadı.")

        rows = conn.execute("""
            SELECT
                s.id AS supplier_id,
                s.name AS supplier_name,
                sp.product_id,
                sp.unit_price,
                sp.available_quantity,
                sp.delivery_days
            FROM supplier_products sp
            JOIN suppliers s ON s.id = sp.supplier_id
            WHERE sp.product_id = ?
            AND sp.available_quantity > 0
            ORDER BY sp.unit_price ASC
        """, (product_id,)).fetchall()

        return [dict(row) for row in rows]