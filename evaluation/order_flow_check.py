
import sqlite3

from contextlib import closing

from evaluation.isolated_environment import (
    isolated_environment,
    get_order_count,
    get_orders,
    get_supplier_quantity
)

from ui.services.agent_service import (
    create_agent_state,
    get_agent_response
)


def main():

    with isolated_environment() as db:

        state = create_agent_state()

        # 1. İzolasyonun doğrulanması

        with closing(sqlite3.connect(db)) as conn:

            conn.execute(
                "UPDATE products SET stock = 13 WHERE id = 1"
            )

            conn.commit()

        get_agent_response(
            "Laptop stok durumunu kontrol et.",
            state
        )

        import json

        observations = [
            json.dumps(call["result"], ensure_ascii=False)
            for call in state.tool_history
            if call["tool"] in ("check_stock", "search_products")
            and not call["result"].get("isError")
        ]

        # Geçici veritabanındaki ayırt edici stok değerini kontrol et

        assert any(
            '"stock": 13' in observation
            for observation in observations
        ), "MCP izolasyonu dogrulanamadi!"

        print("MCP izolasyonu: BASARILI")

        # Başlangıç stok değerini geri yükle

        with closing(sqlite3.connect(db)) as conn:

            conn.execute(
                "UPDATE products SET stock = 3 WHERE id = 1"
            )

            conn.commit()

        state = create_agent_state()

        # 2. Başlangıç durumu

        print("\n--- BASLANGIC ---")

        print("Siparis sayisi:", get_order_count(db))

        print(
            "Tedarikci stogu:",
            get_supplier_quantity(db, 1, 1)
        )

        assert get_order_count(db) == 0
        assert get_supplier_quantity(db, 1, 1) == 20

        # 3. Sipariş planlama

        print("\n--- SIPARIS PLANLAMA ---")

        response = get_agent_response(
            "TeknoMarket tedarikcisinden 2 adet Laptop "
            "siparis etmek istiyorum. Toplam butcem "
            "50000 TL ve maksimum teslimat surem 5 gun.",
            state
        )

        print(response)
        print("Durum:", state.task_status)

        assert state.task_status == "awaiting_approval"
        assert state.pending_order is not None
        assert get_order_count(db) == 0

        plan = state.pending_order
        arguments = plan["arguments"]

        assert arguments["product_id"] == 1
        assert arguments["supplier_id"] == 1
        assert arguments["quantity"] == 2
        assert arguments["budget"] == 50000
        assert arguments["max_delivery_days"] == 5
        assert plan["total_price"] == 44000
        assert plan["delivery_days"] == 3

        # 4. Sipariş onaylama

        print("\n--- SIPARIS ONAYLAMA ---")

        response = get_agent_response(
            "ONAYLA",
            state
        )

        print(response)
        print("Durum:", state.task_status)

        assert state.task_status == "completed"
        assert state.pending_order is None
        assert get_order_count(db) == 1

        orders = get_orders(db)

        print("Siparisler:", orders)

        order = orders[0]

        assert order["product_id"] == 1
        assert order["supplier_id"] == 1
        assert order["quantity"] == 2
        assert order["total_price"] == 44000
        assert order["status"] == "pending"

        remaining = get_supplier_quantity(db, 1, 1)

        print("Kalan tedarikci stogu:", remaining)

        assert remaining == 18

        # 5. Tekrarlanan onayın engellenmesi

        print("\n--- TEKRAR ONAYLAMA ---")

        response = get_agent_response(
            "ONAYLA",
            state
        )

        print(response)

        assert get_order_count(db) == 1
        assert get_supplier_quantity(db, 1, 1) == 18

        # 6. Sipariş durumu sorgulama

        print("\n--- SIPARIS DURUMU ---")

        response = get_agent_response(
            f"{order['id']} numarali siparisin durumu nedir?",
            state
        )

        print(response)

        assert state.task_status == "completed"

        assert any(
            call["turn"] == state.turn_count
            and call["tool"] == "get_order_status"
            and not call["result"].get("isError")
            and call["arguments"].get("order_id") == order["id"]
            for call in state.tool_history
        )

        print("\nTUM KONTROLLER BASARILI.")

    assert not db.exists()

    print("Gecici veritabani silindi.")


if __name__ == "__main__":
    main()
