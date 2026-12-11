from contextlib import closing
from server.database import get_connection


def validate_order_plan(
    product_id: int,
    supplier_id: int,
    quantity: int,
    budget: float,
    max_delivery_days: int
) -> dict:
    """Sipariş planını miktar, bütçe ve teslimat açısından doğrular."""

    if quantity <= 0 or budget < 0 or max_delivery_days < 0:
        raise ValueError("Geçersiz sipariş parametreleri.")

    with closing(get_connection()) as conn:
        offer = conn.execute("""
            SELECT * FROM supplier_products
            WHERE product_id = ? AND supplier_id = ?
        """, (product_id, supplier_id)).fetchone()

        if offer is None:
            return {"valid": False, "reason": "Teklif bulunamadı."}

        total_price = round(offer["unit_price"] * quantity, 2)
        errors = []

        if quantity > offer["available_quantity"]:
            errors.append("Tedarikçi stoğu yetersiz.")

        if total_price > budget:
            errors.append("Bütçe aşılıyor.")

        if offer["delivery_days"] > max_delivery_days:
            errors.append("Teslimat süresi uygun değil.")

        return {
            "valid": not errors,
            "total_price": total_price,
            "delivery_days": offer["delivery_days"],
            "errors": errors
        }


def create_order(
    product_id: int,
    supplier_id: int,
    quantity: int,
    budget: float,
    max_delivery_days: int,
    confirmed: bool = False
) -> dict:
    """Onaylanan ve koşulları sağlayan siparişi oluşturur."""

    if not confirmed:
        raise ValueError("Kullanıcı onayı gerekli.")

    if quantity <= 0 or budget < 0 or max_delivery_days < 0:
        raise ValueError("Geçersiz sipariş parametreleri.")

    with closing(get_connection()) as conn:
        with conn:
            conn.execute("BEGIN IMMEDIATE")

            offer = conn.execute("""
                SELECT * FROM supplier_products
                WHERE product_id = ? AND supplier_id = ?
            """, (product_id, supplier_id)).fetchone()

            if offer is None:
                raise ValueError("Tedarikçi teklifi bulunamadı.")

            total_price = round(offer["unit_price"] * quantity, 2)

            if quantity > offer["available_quantity"]:
                raise ValueError("Tedarikçi stoğu yetersiz.")

            if total_price > budget:
                raise ValueError("Bütçe aşılıyor.")

            if offer["delivery_days"] > max_delivery_days:
                raise ValueError("Teslimat süresi uygun değil.")

            cursor = conn.execute("""
                INSERT INTO orders
                (product_id, supplier_id, quantity, total_price, status)
                VALUES (?, ?, ?, ?, 'pending')
            """, (product_id, supplier_id, quantity, total_price))

            conn.execute("""
                UPDATE supplier_products
                SET available_quantity = available_quantity - ?
                WHERE product_id = ? AND supplier_id = ?
            """, (quantity, product_id, supplier_id))

            return {
                "order_id": cursor.lastrowid,
                "status": "pending",
                "total_price": total_price,
                "quantity": quantity
            }


def get_order_status(order_id: int) -> dict:
    """Siparişin mevcut durumunu sorgular."""

    with closing(get_connection()) as conn:
        order = conn.execute("""
            SELECT * FROM orders WHERE id = ?
        """, (order_id,)).fetchone()

        if order is None:
            raise ValueError("Sipariş bulunamadı.")

        return dict(order)