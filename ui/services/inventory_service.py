import sqlite3
from pathlib import Path
from contextlib import closing
from server.tools.product_tools import find_alternatives
from server.tools.supplier_tools import get_supplier_offers
from server.tools.stock_tools import check_stock

DB_PATH = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "inventory.db"
)


def get_connection():
    conn = sqlite3.connect(
        DB_PATH.as_uri() + "?mode=ro",
        uri=True
    )
    conn.row_factory = sqlite3.Row
    return conn


def get_all_products():
    with closing(get_connection()) as conn:
        rows = conn.execute("""
            SELECT
                id,
                name,
                category,
                price,
                stock,
                min_stock
            FROM products
            ORDER BY id
        """).fetchall()

    products = [dict(row) for row in rows]

    for product in products:
        if product["stock"] == 0:
            product["stock_status"] = "Stok Yok"
        elif product["stock"] <= product["min_stock"]:
            product["stock_status"] = "Kritik"
        else:
            product["stock_status"] = "Yeterli"

    return products

def get_product_details(product_id: int):
    return {
        "product": check_stock(product_id),
        "suppliers": get_supplier_offers(product_id),
        "alternatives": find_alternatives(product_id)
    }