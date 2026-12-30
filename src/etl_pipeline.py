"""
ETL End-to-End Project — Daily E-Commerce Orders
Run:  python etl_pipeline.py
Needs: pip install pandas
Output: warehouse.db with fact_orders (Silver) + daily_sales (Gold)
"""
import pandas as pd
import sqlite3
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
logger = logging.getLogger("etl")

# 1. EXTRACT — read raw, change nothing here
def extract(path="data/orders.csv"):
    logger.info("Extracting...")
    df = pd.read_csv(path)
    logger.info(f"Extracted {len(df)} rows")
    return df

# 2. TRANSFORM — all cleaning + business logic lives here
def transform(df):
    logger.info("Transforming...")
    df = df.drop_duplicates(subset=["order_id"])          # dedupe
    df = df.dropna(subset=["customer_name"])              # DQ rule
    df["order_date"] = pd.to_datetime(df["order_date"])
    df["quantity"] = df["quantity"].astype(int)
    df["price"] = df["price"].astype(float)
    df["total_amount"] = df["quantity"] * df["price"]     # business rule
    df["region"] = df["region"].str.strip().str.title()
    df["customer_name"] = df["customer_name"].str.strip()
    df["loaded_at"] = datetime.now()

    # Data quality — fail fast, never load bad data
    assert df["order_id"].is_unique, "Duplicate order_id found"
    assert df["total_amount"].min() >= 0, "Negative sales found"
    assert len(df) > 0, "No rows to load"
    logger.info(f"Transformed to {len(df)} clean rows")
    return df

# 3. LOAD — full refresh for learning; use upsert in production
def load(df, db="warehouse.db"):
    logger.info("Loading...")
    conn = sqlite3.connect(db)
    df.to_sql("fact_orders", conn, if_exists="replace", index=False)
    daily = df.groupby(["order_date", "region"]).agg(
        total_sales=("total_amount", "sum"),
        order_count=("order_id", "count")
    ).reset_index()
    daily.to_sql("daily_sales", conn, if_exists="replace", index=False)
    conn.close()
    logger.info("Loaded fact_orders and daily_sales")

def run_pipeline():
    try:
        clean = transform(extract())
        load(clean)
        logger.info("ETL finished successfully")
    except Exception as e:
        logger.error(f"ETL failed: {e}")
        raise

if __name__ == "__main__":
    run_pipeline()
