import sqlite3
import random
from datetime import datetime, timedelta
from pathlib import Path
import pandas as pd

random.seed(42)

# مسارات المشروع
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "sql" / "ecommerce.db"
SCHEMA_PATH = BASE_DIR / "sql" / "schema.sql"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# 1) إنشاء بيانات العملاء (150 عميل)
cities = ["Riyadh", "Jeddah", "Madinah", "Dammam", "Khobar"]
segments = ["Consumer", "Corporate", "VIP"]
customers = []
start_signup = datetime(2024, 1, 1)

for i in range(1, 151):
    cid = f"CUST-{i:04d}"
    seg = random.choices(segments, weights=[0.65, 0.25, 0.10])[0]
    city = random.choice(cities)
    signup_date = (start_signup + timedelta(days=random.randint(0, 365))).strftime("%Y-%m-%d")
    customers.append((cid, seg, city, signup_date))

# 2) إنشاء بيانات المنتجات (25 منتج)
catalog = [
    ("Electronics", "Headphones", 180.0),
    ("Electronics", "Smartwatch", 420.0),
    ("Electronics", "Bluetooth Speaker", 150.0),
    ("Electronics", "Wireless Mouse", 75.0),
    ("Electronics", "Keyboard", 160.0),
    ("Fashion", "Sneakers", 290.0),
    ("Fashion", "Jacket", 340.0),
    ("Fashion", "Watch", 520.0),
    ("Fashion", "Backpack", 190.0),
    ("Fashion", "Sunglasses", 210.0),
    ("Home & Kitchen", "Coffee Maker", 380.0),
    ("Home & Kitchen", "Blender", 220.0),
    ("Home & Kitchen", "Air Fryer", 450.0),
    ("Home & Kitchen", "Cookware Set", 610.0),
    ("Home & Kitchen", "Desk Lamp", 110.0),
    ("Books", "Data Science 101", 95.0),
    ("Books", "SQL Mastery", 85.0),
    ("Books", "Python Cookbook", 120.0),
    ("Books", "Business Strategy", 70.0),
    ("Books", "Productivity Guide", 65.0),
    ("Sports", "Yoga Mat", 90.0),
    ("Sports", "Dumbbells Set", 260.0),
    ("Sports", "Running Belt", 55.0),
    ("Sports", "Water Bottle", 45.0),
    ("Sports", "Fitness Tracker", 310.0),
]
products = []
for i, (cat, sub, price) in enumerate(catalog, start=1):
    pid = f"PROD-{i:03d}"
    products.append((pid, cat, sub, price))

# 3) إنشاء الطلبات وبنود الطلبات (600 طلب)
orders = []
order_items = []
statuses = ["Completed", "Cancelled", "Returned"]
order_item_counter = 1

for i in range(1, 601):
    oid = f"ORD-{i:05d}"
    cust = random.choice(customers)
    cid = cust[0]
    signup_dt = datetime.strptime(cust[3], "%Y-%m-%d")
    order_dt = signup_dt + timedelta(days=random.randint(1, 500))
    if order_dt > datetime(2026, 12, 1):
        order_dt = datetime(2026, 12, 1) - timedelta(days=random.randint(0, 60))
    order_date = order_dt.strftime("%Y-%m-%d")
    status = random.choices(statuses, weights=[0.82, 0.11, 0.07])[0]
    orders.append((oid, cid, order_date, status))

    num_items = random.randint(1, 4)
    chosen_products = random.sample(products, num_items)
    for prod in chosen_products:
        item_id = f"ITEM-{order_item_counter:05d}"
        order_item_counter += 1
        qty = random.randint(1, 3)
        order_items.append((item_id, oid, prod[0], qty, prod[3]))

# 4) الاتصال بـ SQLite وتنفيذ السكيما وإدخال البيانات
conn = sqlite3.connect(DB_PATH)
conn.execute("PRAGMA foreign_keys = ON;")

with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
    conn.executescript(f.read())

# تفريغ الجداول بالترتيب العكسي للعلاقات إذا أُعيد تشغيل السكربت
conn.execute("DELETE FROM order_items;")
conn.execute("DELETE FROM orders;")
conn.execute("DELETE FROM products;")
conn.execute("DELETE FROM customers;")

conn.executemany("INSERT INTO customers VALUES (?, ?, ?, ?);", customers)
conn.executemany("INSERT INTO products VALUES (?, ?, ?, ?);", products)
conn.executemany("INSERT INTO orders VALUES (?, ?, ?, ?);", orders)
conn.executemany("INSERT INTO order_items VALUES (?, ?, ?, ?, ?);", order_items)
conn.commit()

# 5) حفظ نسخ CSV في data/processed لاستخدامها لاحقاً في Power BI
for table in ["customers", "products", "orders", "order_items"]:
    df = pd.read_sql_query(f"SELECT * FROM {table}", conn)
    df.to_csv(PROCESSED_DIR / f"{table}.csv", index=False)
    print(f"{table}: {len(df)} rows")

conn.close()
print(f"\nDone! Database saved at: {DB_PATH}")
