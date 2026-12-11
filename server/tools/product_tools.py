from contextlib import closing
from server.database import get_connection


def search_products(query: str) -> list[dict]:
    """Ürün adına veya kategorisine göre arama yapar."""
    if not query.strip():
        raise ValueError("Arama metni boş olamaz.")

    with closing(get_connection()) as conn:
        rows = conn.execute("""
            SELECT * FROM products
            WHERE name LIKE ? OR category LIKE ?
        """, (f"%{query}%", f"%{query}%")).fetchall()

        return [dict(row) for row in rows]


def find_alternatives(product_id: int) -> list[dict]:
    """Aynı kategoride stokta bulunan alternatifleri getirir."""
    with closing(get_connection()) as conn:
        product = conn.execute(
            "SELECT * FROM products WHERE id = ?",
            (product_id,)
        ).fetchone()

        if product is None:
            raise ValueError("Ürün bulunamadı.")

        rows = conn.execute("""
            SELECT * FROM products
            WHERE category = ?
            AND id != ?
            AND stock > 0
            ORDER BY price ASC
        """, (product["category"], product_id)).fetchall()

        return [dict(row) for row in rows]