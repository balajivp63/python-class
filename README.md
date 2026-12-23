# Synthetic order analytics data

`data/orders.csv` contains 10,000 reproducible, entirely synthetic order records
for analytics dashboards and demos. It contains no real customer information.

## Generate the dataset

Requires Python 3.8 or newer; the generator uses only the Python standard
library. From the repository root, run:

```powershell
python scripts\generate_orders.py
```

By default this writes `data/orders.csv` with seed `42`; running it again
produces identical CSV content. Use `--count` to change the number of records,
`--seed` to produce a different deterministic sample, or `--output PATH` to
select another destination.

## Fields

| Field | Description |
|---|---|
| `order_id` | Unique synthetic order identifier. |
| `order_date` | Order date from 2024-01-01 through 2025-12-31 (ISO 8601). |
| `customer_id` | Anonymous synthetic customer key; no names or contact details. |
| `region` | Synthetic sales region: North, South, East, West, or Central. |
| `sales_channel` | Online, Retail, or Marketplace. |
| `product_id`, `product_name`, `category` | Synthetic product catalog attributes. |
| `quantity` | Units in the order. |
| `unit_price` | Per-unit list price in fictional currency units. |
| `discount_pct` | Discount percentage applied to the order's item total. |
| `net_sales` | Quantity × unit price after discount; zero for cancelled orders. |
| `order_cost` | Synthetic product cost; zero for cancelled orders. |
| `profit` | `net_sales` − `order_cost`. |
| `order_status` | Delivered, Shipped, Processing, or Cancelled. |
| `payment_method` | Synthetic payment category. |
| `shipping_days` | Simulated 1–10 day shipping duration for shipped/delivered orders; blank otherwise. |

Prices and totals are represented to two decimal places. Product prices and
costs are fixed in the generator; order dates, quantities, discounts, customers,
regions, channels, statuses, and payment methods are generated from the seeded
Python pseudo-random number generator.

## Dashboard use

Load the CSV as a flat table. Use `order_date` for daily, monthly, or yearly
trends; slice by `region`, `sales_channel`, `category`, `product_name`, and
`order_status`. Useful measures include order count, unique customer count,
units sold (`quantity`), net sales (`net_sales`), and profit (`profit`).
Exclude cancelled orders from order-count or operational KPIs when the metric
is intended to represent fulfilled demand; their sales and cost are already
zero. The repository currently contains the dataset and generator rather than
a dashboard application.
