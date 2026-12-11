from server.database import get_connection
from server.models import create_tables


def seed_data():
    create_tables()
    conn = get_connection()

    products = [
        (1, "Laptop", "Elektronik", 25000, 3, 5),
        (2, "Mouse", "Aksesuar", 450, 50, 10),
        (3, "Klavye", "Aksesuar", 850, 4, 10),
        (4, "Monitor", "Elektronik", 6500, 8, 5),
        (5, "USB Mouse", "Aksesuar", 350, 30, 10),
        (6, "Kablosuz Klavye", "Aksesuar", 1200, 20, 5),
        (7, "Kulaklik", "Aksesuar", 1500, 0, 5),
        (8, "Tablet", "Elektronik", 12000, 2, 5)
    ]

    suppliers = [
        (1, "TeknoMarket", "info@teknomarket.example"),
        (2, "GlobalTech", "info@globaltech.example"),
        (3, "SmartSupply", "info@smartsupply.example")
    ]

    offers = [
        (1, 1, 22000, 20, 3),
        (2, 1, 21000, 10, 7),
        (1, 2, 300, 100, 2),
        (2, 3, 600, 50, 4),
        (3, 3, 650, 80, 2),
        (1, 4, 5500, 30, 3),
        (3, 5, 250, 100, 2),
        (2, 6, 900, 40, 5),
        (1, 7, 1100, 30, 3),
        (3, 7, 1000, 50, 5),
        (2, 8, 10000, 15, 4),
        (3, 8, 10500, 20, 2)
    ]

    conn.executemany(
        "INSERT OR IGNORE INTO products VALUES (?, ?, ?, ?, ?, ?)",
        products
    )

    conn.executemany(
        "INSERT OR IGNORE INTO suppliers VALUES (?, ?, ?)",
        suppliers
    )

    conn.executemany(
        "INSERT OR IGNORE INTO supplier_products VALUES (?, ?, ?, ?, ?)",
        offers
    )

    conn.commit()
    conn.close()

    print("Ornek veriler basariyla eklendi.")


if __name__ == "__main__":
    seed_data()