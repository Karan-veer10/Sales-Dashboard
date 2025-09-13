
# Simple EDA (overview)

This file outlines steps for doing exploratory data analysis on the sales dataset.

1. Load monthly revenue:
```python
import sqlite3
import pandas as pd
conn = sqlite3.connect("data/sales.db")
df = pd.read_sql_query("SELECT sale_date, quantity * unit_price AS amount FROM sales", conn, parse_dates=["sale_date"])
df['month'] = df['sale_date'].dt.to_period('M').dt.to_timestamp()
monthly = df.groupby('month')['amount'].sum().reset_index().sort_values('month')
```

2. Visualize revenue trend:
```python
import matplotlib.pyplot as plt
plt.plot(monthly['month'], monthly['amount'])
plt.title("Monthly Revenue")
plt.xticks(rotation=45)
plt.show()
```

3. Check seasonality by plotting month-of-year averages, and inspect top products and regions using groupby.

4. Use the provided `train_model.py` to train a simple forecasting model (Random Forest) that uses lag features.

