import sqlite3
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "sql" / "ecommerce.db"
OUTPUT_PATH = BASE_DIR / "data" / "processed" / "rfm_segments.csv"

query = """
WITH customer_metrics AS (
    SELECT
        c.customer_id,
        c.segment,
        c.city,
        COUNT(DISTINCT o.order_id) AS frequency,
        ROUND(SUM(oi.quantity * oi.unit_price), 2) AS monetary,
        MAX(o.order_date) AS last_order_date,
        CAST(julianday('2026-12-01') - julianday(MAX(o.order_date)) AS INTEGER) AS recency_days
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    JOIN order_items oi ON o.order_id = oi.order_id
    WHERE o.status = 'Completed'
    GROUP BY c.customer_id, c.segment, c.city
)
SELECT *
FROM customer_metrics;
"""

conn = sqlite3.connect(DB_PATH)
df = pd.read_sql_query(query, conn)
conn.close()

# درجات RFM من 1 إلى 5 (الأقل في recency_days يأخذ 5 لأنه اشترى مؤخراً)
df["r_score"] = pd.qcut(df["recency_days"], q=5, labels=[5, 4, 3, 2, 1]).astype(int)
df["f_score"] = pd.qcut(df["frequency"].rank(method="first"), q=5, labels=[1, 2, 3, 4, 5]).astype(int)
df["m_score"] = pd.qcut(df["monetary"].rank(method="first"), q=5, labels=[1, 2, 3, 4, 5]).astype(int)
df["rfm_score"] = df["r_score"] + df["f_score"] + df["m_score"]

def segment_customer(row):
    if row["r_score"] >= 4 and row["f_score"] >= 4 and row["m_score"] >= 4:
        return "Champions"
    if row["f_score"] >= 4 and row["m_score"] >= 3:
        return "Loyal Customers"
    if row["r_score"] >= 4 and row["f_score"] <= 3:
        return "Potential Loyalists"
    if row["r_score"] <= 2 and row["f_score"] >= 3:
        return "At Risk"
    return "Hibernating"

df["rfm_segment"] = df.apply(segment_customer, axis=1)

df.to_csv(OUTPUT_PATH, index=False)
print("Saved:", OUTPUT_PATH)
print("\nSegment counts:")
print(df["rfm_segment"].value_counts())
