from __future__ import annotations

import random
from datetime import date, timedelta
from pathlib import Path

from .database import connect_writable


PRODUCTS = [
    ("iPhone 15", "phones", 950.0),
    ("AirPods Pro", "audio", 250.0),
    ("MacBook Air", "laptops", 1200.0),
    ("Apple Watch", "wearables", 430.0),
    ("iPad Air", "tablets", 650.0),
    ("Samsung Galaxy S24", "phones", 880.0),
    ("Sony WH-1000XM5", "audio", 330.0),
]

CHANNELS = ["google_ads", "meta_ads", "organic", "email", "tiktok_ads"]
STATUSES = ["paid", "paid", "paid", "paid", "refunded", "cancelled"]


def seed_demo_database(database_path: Path) -> None:
    """Create a small demo e-commerce database."""

    if database_path.exists():
        database_path.unlink()

    with connect_writable(database_path) as conn:
        conn.executescript(
            """
            CREATE TABLE customers (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                country TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE orders (
                id INTEGER PRIMARY KEY,
                customer_id INTEGER NOT NULL,
                product_name TEXT NOT NULL,
                category TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                amount REAL NOT NULL,
                status TEXT NOT NULL,
                channel TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (customer_id) REFERENCES customers(id)
            );
            """
        )

        countries = ["Ukraine", "Poland", "Germany", "Czechia"]
        for customer_id in range(1, 41):
            created = date.today() - timedelta(days=random.randint(30, 400))
            conn.execute(
                "INSERT INTO customers (id, name, country, created_at) VALUES (?, ?, ?, ?)",
                (customer_id, f"Customer {customer_id}", random.choice(countries), created.isoformat()),
            )

        order_id = 1
        for _ in range(240):
            product_name, category, unit_price = random.choice(PRODUCTS)
            quantity = random.choice([1, 1, 1, 2, 3])
            discount = random.choice([0, 0, 0, 0.05, 0.10])
            amount = round(unit_price * quantity * (1 - discount), 2)
            created = date.today() - timedelta(days=random.randint(0, 120))

            conn.execute(
                """
                INSERT INTO orders (
                    id, customer_id, product_name, category, quantity,
                    amount, status, channel, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    order_id,
                    random.randint(1, 40),
                    product_name,
                    category,
                    quantity,
                    amount,
                    random.choice(STATUSES),
                    random.choice(CHANNELS),
                    created.isoformat(),
                ),
            )
            order_id += 1

        conn.commit()
