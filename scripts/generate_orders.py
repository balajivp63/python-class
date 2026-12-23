#!/usr/bin/env python3
"""Generate a reproducible synthetic orders dataset for analytics demos."""

import argparse
import csv
import random
from datetime import date, timedelta
from pathlib import Path


FIELDNAMES = [
    "order_id",
    "order_date",
    "customer_id",
    "region",
    "sales_channel",
    "product_id",
    "product_name",
    "category",
    "quantity",
    "unit_price",
    "discount_pct",
    "net_sales",
    "order_cost",
    "profit",
    "order_status",
    "payment_method",
    "shipping_days",
]

PRODUCTS = [
    ("P001", "Everyday Backpack", "Accessories", 4900, 2450),
    ("P002", "Classic Water Bottle", "Accessories", 1800, 720),
    ("P003", "Wireless Mouse", "Electronics", 3200, 1760),
    ("P004", "Bluetooth Speaker", "Electronics", 7500, 4125),
    ("P005", "Desk Lamp", "Home", 4200, 2100),
    ("P006", "Cotton Throw", "Home", 3600, 1620),
    ("P007", "Trail Running Shoes", "Apparel", 8900, 4450),
    ("P008", "Knit Beanie", "Apparel", 2400, 960),
    ("P009", "Ceramic Mug Set", "Home", 2800, 1120),
    ("P010", "USB-C Hub", "Electronics", 5600, 3080),
    ("P011", "Travel Organizer", "Accessories", 2100, 840),
    ("P012", "Fleece Jacket", "Apparel", 9800, 5390),
    ("P013", "Mechanical Keyboard", "Electronics", 11900, 7140),
    ("P014", "Wool Socks (3-pack)", "Apparel", 2700, 1080),
    ("P015", "Portable Charger", "Electronics", 4500, 2475),
]

REGIONS = ("North", "South", "East", "West", "Central")
CHANNELS = ("Online", "Retail", "Marketplace")
PAYMENT_METHODS = ("Credit Card", "Debit Card", "PayPal", "Gift Card")
ORDER_STATUSES = ("Delivered", "Shipped", "Processing", "Cancelled")
START_DATE = date(2024, 1, 1)
DATE_RANGE_DAYS = (date(2025, 12, 31) - START_DATE).days + 1


def money(cents):
    return "{:.2f}".format(cents / 100)


def generate_rows(count, seed):
    rng = random.Random(seed)
    for order_number in range(1, count + 1):
        product_id, product_name, category, price_cents, cost_cents = rng.choice(PRODUCTS)
        quantity = rng.randint(1, 5)
        discount_pct = rng.choice((0, 0, 0, 5, 10, 15, 20))
        status = rng.choices(ORDER_STATUSES, weights=(64, 18, 14, 4), k=1)[0]

        gross_cents = price_cents * quantity
        sales_cents = (gross_cents * (100 - discount_pct) + 50) // 100
        cost_total_cents = cost_cents * quantity
        if status == "Cancelled":
            sales_cents = 0
            cost_total_cents = 0

        yield {
            "order_id": "ORD-{:05d}".format(order_number),
            "order_date": (START_DATE + timedelta(days=rng.randrange(DATE_RANGE_DAYS))).isoformat(),
            "customer_id": "CUST-{:04d}".format(rng.randint(1, 750)),
            "region": rng.choice(REGIONS),
            "sales_channel": rng.choice(CHANNELS),
            "product_id": product_id,
            "product_name": product_name,
            "category": category,
            "quantity": quantity,
            "unit_price": money(price_cents),
            "discount_pct": "{:.2f}".format(discount_pct),
            "net_sales": money(sales_cents),
            "order_cost": money(cost_total_cents),
            "profit": money(sales_cents - cost_total_cents),
            "order_status": status,
            "payment_method": rng.choice(PAYMENT_METHODS),
            "shipping_days": rng.randint(1, 10) if status in ("Delivered", "Shipped") else "",
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--count", type=int, default=10_000, help="number of orders to generate")
    parser.add_argument("--seed", type=int, default=42, help="random seed for reproducibility")
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "data" / "orders.csv",
        help="destination CSV path (default: data/orders.csv)",
    )
    args = parser.parse_args()
    if args.count < 1:
        parser.error("--count must be at least 1")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="", encoding="utf-8") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(generate_rows(args.count, args.seed))
    print("Wrote {:,} synthetic orders to {}".format(args.count, args.output))


if __name__ == "__main__":
    main()
