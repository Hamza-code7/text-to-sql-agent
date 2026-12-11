import sqlite3
from datetime import date, timedelta
from pathlib import Path

DB_PATH = Path(__file__).parent / "shop.db"

# 30 customers: 9 Islamabad, 8 Lahore, 6 Karachi, 4 Peshawar, 3 Rawalpindi
CITIES = (
    ["Islamabad"] * 9
    + ["Lahore"] * 8
    + ["Karachi"] * 6
    + ["Peshawar"] * 4
    + ["Rawalpindi"] * 3
)
FIRST = ["Ali", "Sara", "Usman", "Ayesha", "Bilal", "Hina", "Zain", "Fatima", "Omar", "Maryam"]
LAST = ["Khan", "Ahmed", "Tariq", "Noor", "Raza", "Malik"]

# (name, category, price)
PRODUCTS = [
    ("Laptop", "Electronics", 850),
    ("Headphones", "Electronics", 60),
    ("Monitor", "Electronics", 220),
    ("Keyboard", "Electronics", 45),
    ("Mouse", "Electronics", 15),
    ("Office Chair", "Furniture", 150),
    ("Desk", "Furniture", 300),
    ("Bookshelf", "Furniture", 180),
    ("Notebook", "Stationery", 3),
    ("Pen Pack", "Stationery", 4),
    ("Stapler", "Stationery", 8),
    ("Desk Lamp", "Furniture", 25),
]


def main() -> None:
    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH)
    conn.executescript(
        """
        CREATE TABLE customers (
            customer_id INTEGER PRIMARY KEY,
            name        TEXT NOT NULL,
            city        TEXT NOT NULL,
            signup_date TEXT NOT NULL
        );
        CREATE TABLE products (
            product_id INTEGER PRIMARY KEY,
            name       TEXT NOT NULL,
            category   TEXT NOT NULL,
            price      REAL NOT NULL
        );
        CREATE TABLE orders (
            order_id    INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL REFERENCES customers(customer_id),
            order_date  TEXT NOT NULL,
            status      TEXT NOT NULL
        );
        CREATE TABLE order_items (
            item_id    INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id   INTEGER NOT NULL REFERENCES orders(order_id),
            product_id INTEGER NOT NULL REFERENCES products(product_id),
            quantity   INTEGER NOT NULL,
            unit_price REAL NOT NULL
        );
        """
    )

    # customers
    for i in range(30):
        name = f"{FIRST[i % 10]} {LAST[i % 6]}"
        signup = date(2025, 1, 1) + timedelta(days=i * 11)
        conn.execute(
            "INSERT INTO customers (name, city, signup_date) VALUES (?, ?, ?)",
            (name, CITIES[i], signup.isoformat()),
        )

    # products
    for name, category, price in PRODUCTS:
        conn.execute(
            "INSERT INTO products (name, category, price) VALUES (?, ?, ?)",
            (name, category, price),
        )

    # 200 orders, each with 1 to 3 items (no random numbers, so it is repeatable)
    for i in range(200):
        customer_id = (i * 7) % 30 + 1
        order_date = date(2026, 1, 1) + timedelta(days=(i * 5) % 330)
        if i % 17 == 0:
            status = "Cancelled"
        elif i % 13 == 0:
            status = "Returned"
        else:
            status = "Delivered"

        cur = conn.execute(
            "INSERT INTO orders (customer_id, order_date, status) VALUES (?, ?, ?)",
            (customer_id, order_date.isoformat(), status),
        )
        order_id = cur.lastrowid

        for k in range(i % 3 + 1):
            product_id = (i * 5 + k * 3) % 12 + 1
            quantity = (i + k) % 4 + 1
            price = PRODUCTS[product_id - 1][2]
            conn.execute(
                "INSERT INTO order_items (order_id, product_id, quantity, unit_price) "
                "VALUES (?, ?, ?, ?)",
                (order_id, product_id, quantity, price),
            )

    conn.commit()
    conn.close()
    print(f"Created {DB_PATH}")


if __name__ == "__main__":
    main()