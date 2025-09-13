
import sqlite3
from datetime import datetime, timedelta
import random
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "sales.db")
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

conn = sqlite3.connect(DB_PATH)
c = conn.cursor()

# Drop tables if exist
c.executescript("""
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS sales;
""")

# Create tables
c.execute("""
CREATE TABLE customers (
    id INTEGER PRIMARY KEY,
    name TEXT,
    region TEXT
)
""")
c.execute("""
CREATE TABLE products (
    id INTEGER PRIMARY KEY,
    name TEXT,
    category TEXT
)
""")
c.execute("""
CREATE TABLE sales (
    id INTEGER PRIMARY KEY,
    sale_date DATE,
    product_id INTEGER,
    customer_id INTEGER,
    quantity INTEGER,
    unit_price REAL,
    FOREIGN KEY(product_id) REFERENCES products(id),
    FOREIGN KEY(customer_id) REFERENCES customers(id)
)
""")

# Insert sample customers
regions = ["North", "South", "East", "West", "Central"]
customers = [("Customer %d" % i, random.choice(regions)) for i in range(1,31)]
c.executemany("INSERT INTO customers (name, region) VALUES (?,?)", customers)

# Insert sample products
products = [
    ("Widget A","Gadgets"),
    ("Widget B","Gadgets"),
    ("Gizmo X","Widgets"),
    ("Gizmo Y","Widgets"),
    ("Service Plan","Services"),
    ("Addon Pack","Accessories"),
]
c.executemany("INSERT INTO products (name, category) VALUES (?,?)", products)

# Insert sample sales over past 12 months
start_date = datetime.now() - timedelta(days=365)
product_ids = [1,2,3,4,5,6]
customer_ids = list(range(1,31))
sale_id = 1
for day in range(0, 365, 2):  # every 2 days
    date = start_date + timedelta(days=day)
    # 1-4 sales that day
    for _ in range(random.randint(1,4)):
        pid = random.choice(product_ids)
        cid = random.choice(customer_ids)
        qty = random.randint(1,10)
        unit_price = round(random.uniform(20,200),2)
        c.execute("INSERT INTO sales (sale_date, product_id, customer_id, quantity, unit_price) VALUES (?,?,?,?,?)",
                  (date.strftime("%Y-%m-%d"), pid, cid, qty, unit_price))
        sale_id += 1

conn.commit()
conn.close()
print("Database created at", DB_PATH)
