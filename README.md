# E-Commerce RFM Analysis & Power BI Dashboard

Relational SQLite data model (`customers`, `products`, `orders`, `order_items`, `rfm_segments`), Python RFM pipeline, and an interactive Power BI report.

## Dashboard Overview
![Dashboard Overview](charts/dashboard_overview.png)

## Key Components
- **DAX Measure:** `Completed Revenue` filtered to completed orders.
- **KPIs:** Total completed revenue and distinct order count.
- **Segmentation:** Customer distribution across RFM segments.
- **Filtering:** Interactive city slicer.
