# Interview story — ETL pipeline (60 seconds)

"I built a small end-to-end ETL pipeline to demonstrate production patterns at small scale. Raw orders land unchanged as Bronze. Transform cleans to Silver: deduplicate on order_id, drop missing customer as a data quality rule, cast types, standardise text, compute total_amount, add loaded_at audit column. Quality gates fail fast — unique order_id, no negative sales, non-empty output — bad data never loads. Load writes fact_orders at one-row-per-order grain and daily_sales Gold aggregated by date and region. Sample data: 9 raw rows with a duplicate and a missing customer become 7 clean orders, Gold totals reconcile to $2,520 against Silver. In production I would replace full refresh with incremental watermark plus MERGE upsert for idempotency, run the same medallion pattern in PySpark on Databricks with Delta, and orchestrate with Airflow retries and alerting. That is the same pattern behind my Wells Fargo work, where re-engineering a critical pipeline cut runtime from 22 hours to 2 hours."

## Likely follow-ups
- Why dedupe keep-first? No updated_at in source; with timestamp, keep latest by ROW_NUMBER.
- Why drop missing customer vs quarantine? Small project drop + log; production quarantine table + alert, never silent loss.
- How scale? Partition by date, PySpark, Delta MERGE, schema evolution mergeSchema, reconciliation gate before publish.
- How test? Unit test asserts 7 rows, unique IDs, $2,520 total; CI runs test on push.
