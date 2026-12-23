# Synthetic order analytics data

This repository contains two reproducible synthetic order datasets. The
multi-table ShopKart dataset in `shopkart_data/` is the dashboard source and is
compatible with Spark-style table joins. The original flat `data/orders.csv`
remains available as a compact standalone sample. Neither contains real
customer information.

## Generate the datasets

Both generators require Python 3.8 or newer and use only the standard library.
Generate the five ShopKart files (10,000 orders by default) from the repository
root:

```powershell
python scripts\generate_shopkart_data.py
```

By default this writes `shopkart_data/orders.csv`, `order_items.csv`,
`customers.csv`, `products.csv`, and `events.jsonl` with seed `42`; running it
again produces identical file contents. Use `--count` to change the number of
orders, `--seed` to produce a different deterministic sample, or `--output-dir`
to select another destination.

The original flat order sample can also be regenerated independently:

```powershell
python scripts\generate_orders.py
```

It writes `data/orders.csv` with seed `42`; use `--count`, `--seed`, or
`--output` to customize that file.

## ShopKart files and fields

| File | Rows by default | Key fields |
|---|---:|---|
| `orders.csv` | 10,000 | Integer `order_id`, integer `customer_id`, ISO `order_date`, `status`, `channel`, `region`, `net_sales`, `order_cost`, `profit`, `payment_method`, and `shipping_days`. |
| `order_items.csv` | 10,000–30,000 | `order_id` joins to orders; integer `product_id` joins to products; `quantity`, `unit_price`, `discount_pct`, `item_total`, `item_cost`, and `profit`. |
| `customers.csv` | 750 | Integer `customer_id`, synthetic `customer_name`, `region`, `segment`, and `signup_date`. |
| `products.csv` | 15 | Integer `product_id`, `product_name`, `category`, `unit_price`, and `unit_cost`. |
| `events.jsonl` | 20,000 | One JSON event per line with `event_id`, UTC `event_time`, `event_type`, integer `order_id` and `customer_id`, `status`, `channel`, and `amount`. |

Use `orders.order_id` to join line items and `orders.customer_id` to join
customers; use `order_items.product_id` to join products. Dates use
`YYYY-MM-DD`, so they can be parsed as Spark `DateType`. IDs are written as
integers, and monetary values are formatted to two decimal places. Cancelled
orders have zero item and order totals.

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

The repository includes a self-contained order overview at `dashboard/index.html`.
It loads `shopkart_data/orders.csv`, `order_items.csv`, `customers.csv`, and
`products.csv`, joining order totals, product categories, and customer names.
It provides net sales, order count, average order value, fulfillment rate,
monthly sales, category sales, order status, and the 10 most recent orders.
Region and channel filters update all dashboard views. Cancelled orders have
zero sales; average order value and fulfillment rate use non-cancelled orders
as their denominator. Amounts are shown in fictional currency units (`CU`).

Because browsers restrict local-file data access, serve the repository root
over HTTP and then open the dashboard:

```powershell
python -m http.server 8000
```

Visit `http://localhost:8000/dashboard/`. Stop the server with Ctrl+C. For
analytics tools, join ShopKart files on the keys above, use `order_date` for
date trends, and slice by `region`, `channel`, product `category`, or `status`.
Useful measures include order count, distinct customer count, units sold,
net sales, and profit. The dashboard uses the order, line-item, customer, and
product CSVs; `events.jsonl` is provided for event-stream analyses.
