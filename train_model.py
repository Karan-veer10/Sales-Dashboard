
"""
train_model.py

Aggregates sales data from SQLite, performs simple feature engineering to create
lag features and month/year indicators, trains a RandomForestRegressor to predict
monthly revenue, and saves the trained model and scaler to disk (model.joblib).

Run:
    python train_model.py
"""
import sqlite3
import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import mean_absolute_error
import joblib

BASE = Path(__file__).parent
DB = BASE / "data" / "sales.db"
MODEL_OUT = BASE / "models"
MODEL_OUT.mkdir(exist_ok=True)

def load_monthly_revenue():
    conn = sqlite3.connect(DB)
    df = pd.read_sql_query(
        "SELECT sale_date, quantity * unit_price AS amount FROM sales", conn, parse_dates=["sale_date"]
    )
    conn.close()
    df['month'] = df['sale_date'].dt.to_period('M').dt.to_timestamp()
    monthly = df.groupby('month')['amount'].sum().reset_index().sort_values('month')
    monthly.columns = ['month','revenue']
    return monthly

def create_features(df):
    df = df.copy()
    df['month_idx'] = range(len(df))
    df['month_of_year'] = df['month'].dt.month
    df['year'] = df['month'].dt.year
    # lag features
    for lag in (1,2,3,6):
        df[f'lag_{lag}'] = df['revenue'].shift(lag)
    df = df.dropna().reset_index(drop=True)
    X = df.drop(columns=['month','revenue'])
    y = df['revenue']
    return X, y, df

def train_and_save():
    monthly = load_monthly_revenue()
    X, y, df_feat = create_features(monthly)
    # TimeSeries split
    tss = TimeSeriesSplit(n_splits=3)
    maes = []
    best_model = None
    for train_idx, test_idx in tss.split(X):
        X_train, X_test = X.iloc[train_idx], X.iloc[test_idx]
        y_train, y_test = y.iloc[train_idx], y.iloc[test_idx]
        model = RandomForestRegressor(n_estimators=200, random_state=42)
        model.fit(X_train, y_train)
        pred = model.predict(X_test)
        mae = mean_absolute_error(y_test, pred)
        maes.append(mae)
        best_model = model
    print("CV MAE scores:", maes, "mean MAE:", np.mean(maes))
    # retrain on all data
    final_model = RandomForestRegressor(n_estimators=300, random_state=42)
    final_model.fit(X, y)
    joblib.dump({'model': final_model, 'feature_cols': X.columns.tolist()}, MODEL_OUT / "model.joblib")
    print("Saved model to", MODEL_OUT / "model.joblib")

if __name__ == "__main__":
    train_and_save()


# Additional evaluation saving
if __name__ == "__main__":
    # Run training and also produce eval metrics and simple plots
    monthly = load_monthly_revenue()
    X, y, df_feat = create_features(monthly)
    # simple train-test split: last 6 months as test if available
    split = int(len(X) * 0.8) if len(X)>=10 else max(1, len(X)-6)
    X_train, X_test = X.iloc[:split], X.iloc[split:]
    y_train, y_test = y.iloc[:split], y.iloc[split:]
    model = RandomForestRegressor(n_estimators=300, random_state=42)
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    from sklearn.metrics import mean_absolute_error, mean_squared_error
    mae = mean_absolute_error(y_test, pred)
    rmse = mean_squared_error(y_test, pred, squared=False)
    print("Final evaluation on holdout - MAE:", mae, "RMSE:", rmse)
    # save metrics to file
    import json, os
    outdir = MODEL_OUT.parent / "reports" / "figs"
    os.makedirs(outdir, exist_ok=True)
    with open(MODEL_OUT.parent / "reports" / "metrics.json", "w") as f:
        json.dump({"mae": mae, "rmse": rmse, "n_train": len(X_train), "n_test": len(X_test)}, f, indent=2)
    # plot actual vs predicted
    import matplotlib.pyplot as plt
    plt.figure(figsize=(8,4))
    plt.plot(range(len(y_test)), y_test.values, label='actual', marker='o')
    plt.plot(range(len(pred)), pred, label='predicted', marker='o')
    plt.legend(); plt.title("Actual vs Predicted (holdout)")
    plt.tight_layout()
    plt.savefig(outdir/"actual_vs_predicted.png")
    plt.close()
    # save model
    joblib.dump({'model': model, 'feature_cols': X.columns.tolist()}, MODEL_OUT / "model.joblib")
    print("Saved model and evaluation artifacts to", MODEL_OUT / "model.joblib")
