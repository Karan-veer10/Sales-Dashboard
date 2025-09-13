# Sales Dashboard Project

## Overview
This project is a **web-based Sales Dashboard** built using **Flask (Python)** for the backend, **SQLite** as the database, and **Chart.js** for frontend data visualization.  
It allows users to view sales metrics such as:

- **Sales Over Time** (monthly revenue trends)
- **Top Products** (by revenue and units sold)
- **Sales by Region**  

The dashboard also includes a **forecasting feature** using a pre-trained model (`model.joblib`) to predict future sales.

---

## Features

1. **Interactive Dashboard**
   - Users can select a date range to filter sales data.
   - Charts are updated dynamically using AJAX calls.

2. **Sales Analytics**
   - **Sales Over Time:** Line chart showing monthly revenue.
   - **Top Products:** Bar chart showing best-selling products.
   - **Sales by Region:** Pie chart displaying revenue by region.

3. **Sales Forecasting**
   - Provides predicted revenue for the next `N` months using a trained machine learning model.
   - Forecast is available via `/api/forecast?months=N`.

4. **REST API Backend**
   - `GET /api/sales_over_time?start=YYYY-MM-DD&end=YYYY-MM-DD`
   - `GET /api/top_products?limit=N`
   - `GET /api/sales_by_region`
   - `GET /api/forecast?months=N`

---

## Project Structure

sales_dashboard_project/
│
├─ app.py # Flask app, routes, and API endpoints
├─ db_init.py # Script to create sample SQLite database
├─ models/
│ └─ model.joblib # Pre-trained forecast model
├─ data/
│ └─ sales.db # SQLite database file
├─ static/
│ ├─ index.html # Dashboard HTML
│ ├─ style.css # CSS for styling
│ └─ main.js # JavaScript for charts & API calls
└─ README.md # This file


---

## Installation

1. Clone the repository:

```bash
git clone <repo-url>
cd sales_dashboard_project

    Install dependencies:

pip install -r requirements.txt

Dependencies include:

    Flask

    pandas

    joblib

    sqlite3 (built-in)

    Chart.js (frontend via CDN)

    Initialize the database (if not already present):

python db_init.py

    Run the Flask app:

python app.py

    Open your browser and go to:

http://127.0.0.1:5000

How It Works

    Frontend (index.html + main.js)

        Uses AJAX to fetch data from Flask API endpoints.

        Chart.js renders dynamic charts for sales metrics.

        Users can filter data by date range or reset charts.

    Backend (app.py)

        Handles API requests, queries the SQLite database, and returns JSON.

        Forecast endpoint loads a pre-trained model and performs iterative prediction.

    Database (sales.db)

        Contains tables: sales, products, customers.

        Stores historical sales data with customer and product info.

    Forecasting

        train_model.py (not included here) is used to train the ML model.

        The model predicts future monthly revenue based on historical trends and lag features.

Usage

    Visit the dashboard homepage.

    Apply date filters to view custom ranges.

    Explore sales metrics through charts.

    Access the forecast endpoint to see predicted sales.

Notes

    The app is intended for development and learning purposes.

    For production deployment, use a production WSGI server like Gunicorn or uWSGI.

    Ensure that models/model.joblib exists before using the forecast API.