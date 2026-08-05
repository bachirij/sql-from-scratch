"""
generate_data.py
----------------
Generates all the datasets for the SQL From Scratch project.
Run this script once before starting the notebooks.

    python datasets/generate_data.py
"""

import os
import random
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
from faker import Faker

fake = Faker("fr_FR")
random.seed(42)
np.random.seed(42)
Faker.seed(42)

OUT = os.path.join(os.path.dirname(__file__))

# ─── helpers ────────────────────────────────────────────────────────────────

def random_date(start: datetime, end: datetime) -> datetime:
    return start + timedelta(seconds=random.randint(0, int((end - start).total_seconds())))


# ─── 1. CUSTOMERS ───────────────────────────────────────────────────────────

def gen_customers(n: int = 500) -> pd.DataFrame:
    countries = ["France", "Belgium", "Switzerland", "Canada", "Spain", "Germany"]
    segments  = ["B2C", "B2B", "Premium"]
    rows = []
    for i in range(1, n + 1):
        rows.append({
            "customer_id": i,
            "first_name":  fake.first_name(),
            "last_name":   fake.last_name(),
            "email":       fake.unique.email(),
            "country":     random.choices(countries, weights=[50, 10, 10, 10, 10, 10])[0],
            "segment":     random.choices(segments,  weights=[60, 25, 15])[0],
            "created_at":  random_date(datetime(2020, 1, 1), datetime(2023, 12, 31)).date(),
        })
    return pd.DataFrame(rows)


# ─── 2. PRODUCTS ────────────────────────────────────────────────────────────

def gen_products() -> pd.DataFrame:
    catalog = [
        # (name, category, unit_price)
        ("Laptop Pro 15",        "Computers",     1299.99),
        ("Laptop Lite 13",       "Computers",      749.00),
        ("Mechanical Keyboard",  "Peripherals",     89.99),
        ("Wireless Mouse",       "Peripherals",     39.99),
        ("27\" 4K Monitor",       "Peripherals",    349.00),
        ("Bluetooth Headphones", "Audio",          129.00),
        ("Portable Speaker",     "Audio",           79.99),
        ("2m USB-C Cable",       "Accessories",     12.99),
        ("7-Port USB Hub",       "Accessories",     34.99),
        ("HD Webcam",            "Peripherals",     59.99),
        ("1TB SSD",              "Storage",         89.99),
        ("4TB Hard Drive",       "Storage",         79.00),
        ("65W Fast Charger",     "Accessories",     29.99),
        ("XL Mouse Pad",         "Accessories",     19.99),
        ("10\" Tablet",           "Tablets",        399.00),
        ("Tablet Stylus",        "Tablets",         49.99),
        ("Wi-Fi 6 Router",       "Networking",     119.00),
        ("8-Port Switch",        "Networking",      49.99),
        ("Power Bank",           "Accessories",     39.99),
        ("LED Desk Lamp",        "Office",          24.99),
    ]

    rows = []
    for i, (name, cat, price) in enumerate(catalog, start=1):
        rows.append({
            "product_id": i,
            "name": name,
            "category": cat,
            "unit_price": price,
            "in_stock": random.choice([True, True, True, False]),
        })

    return pd.DataFrame(rows)


# ─── 3. ORDERS ──────────────────────────────────────────────────────────────

def gen_orders(customers: pd.DataFrame, n: int = 2000) -> pd.DataFrame:
    statuses = ["completed", "completed", "completed", "returned", "cancelled"]
    rows = []
    for i in range(1, n + 1):
        customer = customers.sample(1).iloc[0]
        order_date = random_date(datetime(2021, 1, 1), datetime(2023, 12, 31))
        rows.append({
            "order_id":    i,
            "customer_id": customer["customer_id"],
            "order_date":  order_date.date(),
            "status":      random.choice(statuses),
            "channel":     random.choice(["web", "web", "mobile", "marketplace"]),
        })
    return pd.DataFrame(rows)


# ─── 4. ORDER ITEMS ─────────────────────────────────────────────────────────

def gen_order_items(orders: pd.DataFrame, products: pd.DataFrame) -> pd.DataFrame:
    rows = []
    item_id = 1
    for _, order in orders.iterrows():
        nb_items = random.choices([1, 2, 3, 4], weights=[50, 30, 15, 5])[0]
        chosen = products.sample(nb_items, replace=False)
        for _, prod in chosen.iterrows():
            qty = random.randint(1, 4)
            discount = random.choices([0.0, 0.05, 0.10, 0.15], weights=[60, 20, 15, 5])[0]
            rows.append({
                "item_id":    item_id,
                "order_id":   order["order_id"],
                "product_id": prod["product_id"],
                "quantity":   qty,
                "unit_price": prod["unit_price"],
                "discount":   discount,
                "total_price": round(qty * prod["unit_price"] * (1 - discount), 2),
            })
            item_id += 1
    return pd.DataFrame(rows)


# ─── 5. ENERGY CONSUMPTION ──────────────────────────────────────────────────

def gen_energy(n_sites: int = 10, days: int = 365) -> pd.DataFrame:
    sites = [f"Site_{i:02d}" for i in range(1, n_sites + 1)]
    regions = ["Île-de-France", "Auvergne-Rhône-Alpes", "PACA", "Occitanie", "Bretagne"]
    site_region = {s: random.choice(regions) for s in sites}
    rows = []
    start = datetime(2023, 1, 1)
    for day in range(days):
        d = (start + timedelta(days=day)).date()
        for site in sites:
            base = random.uniform(200, 800)
            # seasonality: more in winter
            month = d.month
            seasonal = 1.3 if month in [12, 1, 2] else (0.85 if month in [6, 7, 8] else 1.0)
            rows.append({
                "date":        d,
                "site_id":     site,
                "region":      site_region[site],
                "consumption_kwh": round(base * seasonal * random.uniform(0.85, 1.15), 1),
                "temperature_c":   round(random.gauss(12, 8), 1),
            })
    return pd.DataFrame(rows)


# ─── MAIN ───────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("[START]  Generate datasets...")

    customers   = gen_customers()
    products    = gen_products()
    orders      = gen_orders(customers)
    order_items = gen_order_items(orders, products)
    energy      = gen_energy()

    customers.to_csv(  f"{OUT}/customers.csv",    index=False)
    products.to_csv(   f"{OUT}/products.csv",     index=False)
    orders.to_csv(     f"{OUT}/orders.csv",       index=False)
    order_items.to_csv(f"{OUT}/order_items.csv",  index=False)
    energy.to_csv(     f"{OUT}/energy.csv",       index=False)

    print(f"  [DONE] customers.csv     — {len(customers):>6} lignes")
    print(f"  [DONE] products.csv      — {len(products):>6} lignes")
    print(f"  [DONE] orders.csv        — {len(orders):>6} lignes")
    print(f"  [DONE] order_items.csv   — {len(order_items):>6} lignes")
    print(f"  [DONE] energy.csv        — {len(energy):>6} lignes")
    print("\n [END] All datasets are downloaded in /datasets/")
    
