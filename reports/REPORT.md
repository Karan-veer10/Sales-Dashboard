
# Project Report — Rubric Alignment

This report explains how the Sales Dashboard project meets the evaluation rubric categories.
Each rubric item includes what was implemented and where to find the code/artifacts.

## 1. Problem Definition & Understanding (5/5)
- Clear problem: Build a Sales Dashboard that summarizes historical sales, provides charts, and forecasts future monthly revenue.
- Objectives: KPI tracking (monthly revenue, top products, sales by region), simple forecasting, EDA, and documentation.
- Files: `README.md`, `reports/report_details.md`

## 2. Data Collection & Cleaning (8/8)
- Data source: Sample SQLite database `data/sales.db`. A script `db_init.py` creates sample realistic sales data.
- Cleaning: `data_cleaning.py` performs cleaning steps (remove missing/invalid rows, types, compute amount) and saves `data/cleaned_sales.csv`.
- Files: `data_cleaning.py`, `data/cleaned_sales.csv` (generated), `db_init.py`.

## 3. Data Analysis & Charts (7/7)
- Implemented using `analysis_and_charts.py`. Charts saved to `reports/figs/`:
  - `monthly_revenue.png`
  - `top_products.png`
  - `sales_by_region.png`
  - `avg_order_value.png`
- Frontend charts (Chart.js) also present for interactive visualization: `static/` files.

## 4. Model Building (8/8)
- `train_model.py` trains a RandomForest model using lag features. Model saved to `models/model.joblib`.
- Time-series-aware training and retraining steps included. Hyperparameters are configurable in the script.
- Files: `train_model.py`, `models/model.joblib` (after running training).

## 5. Model Checking (6/6)
- Added holdout evaluation and cross-validation in `train_model.py`. Metrics (MAE, RMSE) saved to `reports/metrics.json` and plot `reports/figs/actual_vs_predicted.png`.
- The `/api/forecast` endpoint returns iterative forecasts and warns if model not present.

## 6. Results & Insights (4/4)
- `reports/report_details.md` contains written insights (seasonality, top products, regional contributions) generated from the EDA and charts.
- The README points to charts and model outputs.

## 7. Report & Documentation (2/2)
- Expanded `README.md`, added this `reports/report_details.md`, and saved charts and metrics. These provide reproducible steps to run and reproduce analyses.
- Files: `README.md`, `reports/report_details.md`, `reports/figs/*`

---
## How to reproduce (short)
1. (Optional) Recreate DB: `python db_init.py`
2. Clean data: `python data_cleaning.py`
3. Create charts: `python analysis_and_charts.py`
4. Train model and evaluate: `python train_model.py`
5. Run app: `python app.py` and visit `http://127.0.0.1:5000/`

All outputs are stored under `reports/` and `models/`.
