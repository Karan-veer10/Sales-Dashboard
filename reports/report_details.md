
# Report Details & Insights

## Overview
- Data covers 2024-09 to 2025-09.
- Total revenue: 259359.86
- Number of transactions: 448

## Seasonality & Trend
- Monthly revenue shows range from 9881.02 to 23061.35.
- (See `reports/figs/monthly_revenue.png` for trend.)

## Top Products
- Top 5 products by revenue:
- Addon Pack: 50009.23
- Gizmo X: 46305.81
- Widget B: 44644.78
- Gizmo Y: 44271.78
- Widget A: 42815.85

## Regional Contribution
- Revenue by region:
- East: 78944.28
- Central: 71432.14
- South: 48201.61
- North: 43719.08
- West: 17062.75

## Model performance (after training)
- A simple RandomForest forecast model is trained. Check `reports/metrics.json` for MAE/RMSE and `reports/figs/actual_vs_predicted.png` for visual check.

## Recommendations / Next steps
1. Add richer features: promotions, price discounts, return flags, product hierarchy.
2. Use more advanced forecasting (Prophet/SARIMA/ETS) for clear seasonality capture.
3. Add A/B testing & uplift analysis for marketing promotions.
4. Schedule periodic retraining and include hyperparameter tuning.

