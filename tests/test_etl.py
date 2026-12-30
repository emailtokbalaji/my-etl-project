import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from etl_pipeline import extract, transform

def test_pipeline_counts_and_total():
    clean = transform(extract("data/orders.csv"))
    assert len(clean) == 7
    assert clean["order_id"].is_unique
    assert clean["total_amount"].sum() == 2520
