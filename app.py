import os
import sqlite3
import joblib
import pandas as pd
from flask import Flask, jsonify, send_from_directory, request

# --------------------
# Config
# --------------------
BASE_DIR = os.path.dirname(__file__)
DB_PATH = os.path.join(BASE_DIR, "data", "sales.db")
MODEL_PATH = os.path.join(BASE_DIR, "models", "model.joblib")

app = Flask(__name__, static_folder="static", static_url_path="/static")

# --------------------
# DB helper
# --------------------
def query_db(query, params=()):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute(query, params)
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows

# --------------------
# Routes
# --------------------
@app.route("/")
def index():
    return send_from_directory("static", "index.html")

@app.route("/<path:filename>")
def static_files(filename):
    return send_from_directory("static", filename)

@app.route("/api/sales_over_time")
def sales_over_time():
    start = request.args.get("start")
    end = request.args.get("end")
    q = "SELECT strftime('%Y-%m', sale_date) AS month, SUM(quantity * unit_price) AS revenue FROM sales"
    params = []
    if start or end:
        q += " WHERE 1=1"
        if start:
            q += " AND sale_date >= ?"
            params.append(start)
        if end:
            q += " AND sale_date <= ?"
            params.append(end)
    q += " GROUP BY month ORDER BY month"
    rows = query_db(q, params)
    return jsonify(rows)

@app.route("/api/top_products")
def top_products():
    limit = int(request.args.get("limit", 5))
    q = """
        SELECT p.name AS product, SUM(s.quantity * s.unit_price) AS revenue, SUM(s.quantity) AS units
        FROM sales s
        JOIN products p ON s.product_id = p.id
        GROUP BY p.id
        ORDER BY revenue DESC
        LIMIT ?
    """
    rows = query_db(q, (limit,))
    return jsonify(rows)

@app.route("/api/sales_by_region")
def sales_by_region():
    q = """
        SELECT c.region AS region, SUM(s.quantity * s.unit_price) AS revenue
        FROM sales s
        JOIN customers c ON s.customer_id = c.id
        GROUP BY c.region
    """
    rows = query_db(q)
    return jsonify(rows)

@app.route("/api/forecast")
def forecast():
    """
    Returns forecast for next `months` months (query param months, default 6)
    """
    months = int(request.args.get("months", 6))

    if not os.path.exists(MODEL_PATH):
        return jsonify({"error": "Model not found. Run `python train_model.py` first."}), 400

    # Load historical data
    data = query_db("""
        SELECT strftime('%Y-%m', sale_date) AS month, SUM(quantity * unit_price) AS revenue
        FROM sales
        GROUP BY month
        ORDER BY month
    """)
    df = pd.DataFrame(data)
    df['month'] = pd.to_datetime(df['month'] + "-01")
    df['month_idx'] = range(len(df))
    df['month_of_year'] = df['month'].dt.month
    df['year'] = df['month'].dt.year

    # Create lag features
    for lag in (1, 2, 3, 6):
        df[f'lag_{lag}'] = df['revenue'].shift(lag)

    df_full = df.copy()

    # Load model
    model_data = joblib.load(MODEL_PATH)
    model = model_data['model']
    feat_cols = model_data['feature_cols']

    preds = []
    for i in range(months):
        next_idx = df_full['month_idx'].iloc[-1] + 1
        next_month = df_full['month'].iloc[-1] + pd.DateOffset(months=1)

        row = {
            'month_idx': next_idx,
            'month_of_year': next_month.month,
            'year': next_month.year
        }

        # Lag values
        all_revs = list(df_full['revenue'])
        for lag in (1, 2, 3, 6):
            row[f'lag_{lag}'] = all_revs[-lag] if len(all_revs) >= lag else None

        X_row = pd.DataFrame([row])[feat_cols]
        pred = float(model.predict(X_row)[0])
        preds.append({"month": next_month.strftime("%Y-%m"), "forecast": pred})

        # Append predicted row for next iteration
        new_row = row.copy()
        new_row['revenue'] = pred
        df_full = pd.concat([df_full, pd.DataFrame([new_row])], ignore_index=True)

    return jsonify(preds)

# --------------------
# Run app
# --------------------
if __name__ == "__main__":
    if not os.path.exists(DB_PATH):
        print("Database not found. Run `python db_init.py` to create sample database.")
    app.run(debug=True)
