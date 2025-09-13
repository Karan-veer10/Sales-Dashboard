
"""
import_to_sqlite.py

Reads data/cleaned_sales.csv and imports into SQLite database at data/sales.db.
Creates tables: products, customers, sales (with foreign keys to products/customers).
This script is idempotent - it will drop existing tables and recreate them.
"""
import pandas as pd, sqlite3, os
BASE = os.path.dirname(__file__)
DB = os.path.join(BASE, "data", "sales.db")
CSV = os.path.join(BASE, "data", "cleaned_sales.csv")

if not os.path.exists(CSV):
    raise FileNotFoundError("Cleaned CSV not found. Run data_cleaning.py first.")

df = pd.read_csv(CSV, parse_dates=["sale_date"])
df['sale_date'] = df['sale_date'].astype(str)  # store as text YYYY-MM-DD

conn = sqlite3.connect(DB)
cur = conn.cursor()

# Drop tables if exist
cur.executescript("""
PRAGMA foreign_keys = OFF;
DROP TABLE IF EXISTS sales;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;
PRAGMA foreign_keys = ON;
""")

# Create tables
cur.execute("""CREATE TABLE products (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT UNIQUE, category TEXT)""")
cur.execute("""CREATE TABLE customers (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT UNIQUE, region TEXT)""")
cur.execute("""
CREATE TABLE sales (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sale_date TEXT,
    product_id INTEGER,
    customer_id INTEGER,
    quantity INTEGER,
    unit_price REAL,
    FOREIGN KEY(product_id) REFERENCES products(id),
    FOREIGN KEY(customer_id) REFERENCES customers(id)
)
""")

# Insert unique products and customers
products = df[['product','category']].drop_duplicates().values.tolist()
for name, category in products:
    cur.execute("INSERT INTO products (name, category) VALUES (?,?)", (name, category))

customers = df[['customer','region']].drop_duplicates().values.tolist()
for name, region in customers:
    cur.execute("INSERT INTO customers (name, region) VALUES (?,?)", (name, region))

# Build mapping
prod_map = {row[1]: row[0] for row in cur.execute("SELECT id, name FROM products").fetchall()}
cust_map = {row[1]: row[0] for row in cur.execute("SELECT id, name FROM customers").fetchall()}

# Insert sales
insert_sql = "INSERT INTO sales (sale_date, product_id, customer_id, quantity, unit_price) VALUES (?,?,?,?,?)"
to_insert = []
for _, r in df.iterrows():
    pid = prod_map[r['product']]
    cid = cust_map[r['customer']]
    to_insert.append((r['sale_date'][:10], int(r['quantity']), float(r['unit_price'])) if False else None)

# We'll insert properly using dataframe iterrows
for _, r in df.iterrows():
    pid = prod_map[r['product']]
    cid = cust_map[r['customer']]
    cur.execute(insert_sql, (r['sale_date'][:10], pid, cid, int(r['quantity']), float(r['unit_price'])))

conn.commit()
conn.close()
print("Imported cleaned CSV into", DB)
