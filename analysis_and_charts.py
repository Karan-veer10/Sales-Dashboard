
"""
analysis_and_charts.py

Prefers to read cleaned data from SQLite database if present, otherwise from data/cleaned_sales.csv.
Creates key charts saved to reports/figs:
- monthly_revenue.png
- top_products.png
- sales_by_region.png
- avg_order_value.png
"""
import pandas as pd, matplotlib.pyplot as plt, os, sqlite3
BASE = os.path.dirname(__file__)
DB = os.path.join(BASE, "data", "sales.db")
CSV = os.path.join(BASE, "data", "cleaned_sales.csv")
OUTDIR = os.path.join(BASE, "reports", "figs")
os.makedirs(OUTDIR, exist_ok=True)

def load_from_db():
    conn = sqlite3.connect(DB)
    q = """
    SELECT s.sale_date as sale_date, p.name as product, p.category as category, c.name as customer, c.region as region, s.quantity as quantity, s.unit_price as unit_price
    FROM sales s
    LEFT JOIN products p ON s.product_id = p.id
    LEFT JOIN customers c ON s.customer_id = c.id
    """
    df = pd.read_sql_query(q, conn, parse_dates=["sale_date"])
    conn.close()
    return df

if os.path.exists(DB):
    df = load_from_db()
else:
    df = pd.read_csv(CSV, parse_dates=["sale_date"])

df['amount'] = df['quantity'] * df['unit_price']
df['month'] = df['sale_date'].dt.to_period('M').dt.to_timestamp()

# monthly revenue
monthly = df.groupby('month')['amount'].sum().reset_index()
plt.figure(figsize=(8,4))
plt.plot(monthly['month'], monthly['amount'], marker='o')
plt.title("Monthly Revenue")
plt.xlabel("Month")
plt.ylabel("Revenue")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(os.path.join(OUTDIR, "monthly_revenue.png"))
plt.close()

# top products by revenue
prod = df.groupby('product')['amount'].sum().sort_values(ascending=False).head(10)
plt.figure(figsize=(6,4))
prod.plot(kind='barh')
plt.title("Top Products by Revenue (Top 10)")
plt.xlabel("Revenue")
plt.tight_layout()
plt.savefig(os.path.join(OUTDIR, "top_products.png"))
plt.close()

# sales by region (pie)
reg = df.groupby('region')['amount'].sum()
plt.figure(figsize=(6,6))
reg.plot(kind='pie', autopct='%1.1f%%', ylabel='')
plt.title("Sales by Region")
plt.tight_layout()
plt.savefig(os.path.join(OUTDIR, "sales_by_region.png"))
plt.close()

# average order value over time (monthly)
aov = df.groupby('month').apply(lambda g: g['amount'].sum()/g['sale_date'].nunique()).reset_index(name='aov')
plt.figure(figsize=(8,4))
plt.plot(aov['month'], aov['aov'], marker='o')
plt.title("Average Order Value (Monthly)")
plt.xlabel("Month")
plt.ylabel("AOV")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(os.path.join(OUTDIR, "avg_order_value.png"))
plt.close()

print("Charts saved to", OUTDIR)
