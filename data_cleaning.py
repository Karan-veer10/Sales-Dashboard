
"""
data_cleaning.py

Performs data extraction from SQLite, demonstrates cleaning steps and saves cleaned CSV:
- ensures dates parsed
- removes negative/zero quantities and prices
- fills missing product/customer references (if any) by dropping those rows
- saves cleaned CSV to data/cleaned_sales.csv
"""
import sqlite3, pandas as pd, os
BASE = os.path.dirname(__file__)
DB = os.path.join(BASE, "data", "sales.db")
OUT = os.path.join(BASE, "data", "cleaned_sales.csv")

conn = sqlite3.connect(DB)
df = pd.read_sql_query("SELECT s.id as sale_id, sale_date, p.name as product, p.category, c.name as customer, c.region, quantity, unit_price FROM sales s LEFT JOIN products p ON s.product_id=p.id LEFT JOIN customers c ON s.customer_id=c.id", conn, parse_dates=["sale_date"])
conn.close()

# Cleaning steps
# 1. Drop rows with missing critical fields
df = df.dropna(subset=["sale_date","product","customer","quantity","unit_price"])

# 2. Ensure numeric columns are proper types
df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")

# 3. Remove non-positive quantities or prices
df = df[(df["quantity"]>0) & (df["unit_price"]>0)]

# 4. Create amount column
df["amount"] = df["quantity"] * df["unit_price"]

# 5. Sort and save
df = df.sort_values("sale_date").reset_index(drop=True)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
df.to_csv(OUT, index=False)
print("Cleaned data saved to", OUT)

# After cleaning, import into SQLite for SQL-based workflows
try:
    import import_to_sqlite
    print("Imported cleaned data into SQLite (via import_to_sqlite.py).")
except Exception as e:
    print("Warning: could not import into SQLite:", e)
