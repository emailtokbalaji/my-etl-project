# ETL End-to-End Project — Daily E-Commerce Orders

A small end-to-end data pipeline that takes messy raw orders, cleans and validates them, and loads analytics-ready tables. Built to demonstrate production data engineering patterns at small scale: medallion layers, deduplication, data quality gates, and reconciliation.

## Architecture

```
data/orders.csv (Bronze — raw, unchanged)
        |
        v  extract()
   Transform (Silver — dedupe, null handling, type casting, business rules)
        |
        v  load()
warehouse.db
  ├── fact_orders   (Silver — one row per clean order)
  └── daily_sales   (Gold — sales aggregated by date and region)
```

- **Bronze:** raw CSV exactly as received. Never edited.
- **Silver:** `fact_orders` — deduplicated, typed, validated orders.
- **Gold:** `daily_sales` — business-ready aggregate for reporting.

## What the pipeline does

1. **Extract** — read raw orders CSV, log row count.
2. **Transform**
   - Deduplicate on `order_id` (keep first)
   - Drop rows with missing `customer_name` (data quality rule)
   - Cast `order_date` to date, `quantity` to int, `price` to float
   - Compute `total_amount = quantity * price`
   - Standardise text (`region`, `customer_name` trimmed and title-cased)
   - Add `loaded_at` audit timestamp
3. **Data quality gates — fail fast, never load bad data**
   - `order_id` must be unique after dedupe
   - No negative sales amounts
   - At least one row must survive cleaning
4. **Load** — write `fact_orders` and `daily_sales` to SQLite warehouse.

## Sample data result

- Raw input: 9 rows (includes 1 duplicate order, 1 missing customer name, inconsistent spacing in region)
- Clean output: 7 orders in `fact_orders`
- Gold total: daily sales sum to **$2,520**, reconciled against clean order totals

## How to run

```bash
pip install pandas
python etl_pipeline.py
```

Output: `warehouse.db` with `fact_orders` and `daily_sales` tables, plus INFO logs for each stage.

## Tech stack

- Python, pandas
- SQLite (warehouse stand-in; same modelling pattern applies to Snowflake/BigQuery/Redshift)
- Logging, assertions as data quality checks

## Production notes

- Load uses full refresh for learning; production would use incremental load with watermark + MERGE upsert for idempotency.
- Same Bronze → Silver → Gold pattern scales to PySpark on Databricks with Delta Lake and Airflow orchestration.
- Next steps: PySpark version, Airflow DAG, schema evolution handling, automated tests.

## Author

Balaji Kumaraguruparan — Lead Data Engineer
[LinkedIn](https://www.linkedin.com/in/balaji-kumaraguruparan) · [GitHub](https://github.com/emailtokbalaji)
