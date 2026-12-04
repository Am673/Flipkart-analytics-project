# Flipkart Product Analytics Dashboard

## Overview
Cleaning, feature engineering and analysis of a Flipkart product dataset (33,334 rows),
with the clean data stored in MySQL and explored through a Streamlit dashboard.

## Project structure
- `cleaning_notebook.ipynb`: data cleaning, preprocessing, feature engineering, MySQL load
- `app.py`: Streamlit dashboard with SQL-based analysis
- `other_products_clean.csv`: cleaned dataset
- `requirements.txt`: Python libraries

## Requirements
pandas, numpy, sqlalchemy, pymysql, streamlit, plotly, MySQL 8+

## Setup
1. Install libraries: `pip install -r requirements.txt`
2. Create the database: `CREATE DATABASE flipkart_db;`
3. Run the notebook to clean the data and load table `products_clean`.
4. Set environment variables: `DB_USER`, `DB_PASSWORD`, `DB_HOST` (default localhost), `DB_NAME` (default flipkart_db).
5. Start the dashboard: `streamlit run app.py`

## Data note
The dataset appears to be synthetic: category averages for price, discount and rating are almost identical.

## Cleaning summary
- No duplicate rows
- Missing retail_price and rating filled with the sub_category median
- Discount amount, discount price, price difference and discount percentage recalculated
- Missing rating_category filled from rating

## Repository
GitHub: https://github.com/Am673/Flipkart-analytics-project