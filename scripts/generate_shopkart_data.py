#!/usr/bin/env python3
"""Generate reproducible synthetic ShopKart orders, dimensions, and events."""

import argparse
import csv
import json
import random
from datetime import date, datetime, timedelta, timezone
from pathlib import Path


PRODUCTS = [
    (1001, "Everyday Backpack", "Accessories", 4900, 2450),
    (1002, "Classic Water Bottle", "Accessories", 1800, 720),
    (1003, "Wireless Mouse", "Electronics", 3200, 1760),
    (1004, "Bluetooth Speaker", "Electronics", 7500, 4125),
    (1005, "Desk Lamp", "Home", 4200, 2100),
    (1006, "Cotton Throw", "Home", 3600, 1620),
    (1007, "Trail Running Shoes", "Apparel", 8900, 4450),
    (1008, "Knit Beanie", "Apparel", 2400, 960),
    (1009, "Ceramic Mug Set", "Home", 2800, 1120),
    (1010, "USB-C Hub", "Electronics", 5600, 3080),
    (1011, "Travel Organizer", "Accessories", 2100, 840),
    (1012, "Fleece Jacket", "Apparel", 9800, 5390),
    (1013, "Mechanical Keyboard", "Electronics", 11900, 7140),
    (1014, "Wool Socks (3-pack)", "Apparel", 2700, 1080),
    (1015, "Portable Charger", "Electronics", 4500, 2475),
]
REGIONS = ("North", "South", "East", "West", "Central")
CHANNELS = ("Online", "Retail", "Marketplace")
PAYMENT_METHODS = ("Credit Card", "Debit Card", "PayPal", "Gift Card")
STATUSES = ("Delivered", "Shipped", "Processing", "Cancelled")
START_DATE = date(2024, 1, 1)
DATE_RANGE_DAYS = (date(2025, 12, 31) - START_DATE).days + 1
FIRST_NAMES = ("Alex", "Avery", "Casey", "Jordan", "Morgan", "Riley", "Sam", "Taylor")
LAST_NAMES = ("Bennett", "Carter", "Hayes", "Morgan", "Parker", "Reed", "Rivera", "Shaw")

ORDERS_FIELDS = [
    "order_id", "customer_id", "order_date", "status", "channel", "region",
    "payment_method", "shipping_days", "net_sales", "order_cost", "profit",
]
ITEM_FIELDS = [
    "order_id", "product_id", "quantity", "unit_price", "discount_pct",
    "item_total", "item_cost", "profit",
]
CUSTOMER_FIELDS = ["customer_id", "customer_name", "region", "segment", "signup_date"]
PRODUCT_FIELDS = ["product_id", "product_name", "category", "unit_price", "unit_cost"]


def money(cents):
    return "{:.2f}".format(cents / 100)


def write_csv(path, fields, records):
    with path.open("w", newline="", encoding="utf-8") as output_file:
        writer = csv.DictWriter(output_file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)


def generate(output_dir, order_count, seed):
    rng = random.Random(seed)
    output_dir.mkdir(parents=True, exist_ok=True)

    products = [
        {
            "product_id": product_id,
            "product_name": name,
            "category": category,
            "unit_price": money(price),
            "unit_cost": money(cost),
        }
        for product_id, name, category, price, cost in PRODUCTS
    ]
    products_by_id = {product["product_id"]: product for product in products}

    customers = []
    for customer_id in range(1, 751):
        signup_date = date(2021, 1, 1) + timedelta(days=rng.randrange(1095))
        customers.append(
            {
                "customer_id": customer_id,
                "customer_name": "{} {}".format(rng.choice(FIRST_NAMES), rng.choice(LAST_NAMES)),
                "region": rng.choice(REGIONS),
                "segment": rng.choice(("Consumer", "Business", "Premium")),
                "signup_date": signup_date.isoformat(),
            }
        )
    customers_by_id = {customer["customer_id"]: customer for customer in customers}

    orders = []
    order_items = []
    events = []
    for order_id in range(1, order_count + 1):
        customer_id = rng.randint(1, len(customers))
        customer = customers_by_id[customer_id]
        order_date = START_DATE + timedelta(days=rng.randrange(DATE_RANGE_DAYS))
        status = rng.choices(STATUSES, weights=(64, 18, 14, 4), k=1)[0]
        channel = rng.choice(CHANNELS)
        shipping_days = rng.randint(1, 10) if status in ("Delivered", "Shipped") else ""

        order_sales = 0
        order_cost = 0
        product_count = rng.randint(1, 3)
        for product_id in rng.sample(list(products_by_id), product_count):
            product = products_by_id[product_id]
            quantity = rng.randint(1, 5)
            discount_pct = rng.choice((0, 0, 0, 5, 10, 15, 20))
            unit_price_cents = int(round(float(product["unit_price"]) * 100))
            unit_cost_cents = int(round(float(product["unit_cost"]) * 100))
            item_total = (unit_price_cents * quantity * (100 - discount_pct) + 50) // 100
            item_cost = unit_cost_cents * quantity
            if status == "Cancelled":
                item_total = 0
                item_cost = 0
            item_profit = item_total - item_cost
            order_sales += item_total
            order_cost += item_cost
            order_items.append(
                {
                    "order_id": order_id,
                    "product_id": product_id,
                    "quantity": quantity,
                    "unit_price": product["unit_price"],
                    "discount_pct": "{:.2f}".format(discount_pct),
                    "item_total": money(item_total),
                    "item_cost": money(item_cost),
                    "profit": money(item_profit),
                }
            )

        order = {
            "order_id": order_id,
            "customer_id": customer_id,
            "order_date": order_date.isoformat(),
            "status": status,
            "channel": channel,
            "region": customer["region"],
            "payment_method": rng.choice(PAYMENT_METHODS),
            "shipping_days": shipping_days,
            "net_sales": money(order_sales),
            "order_cost": money(order_cost),
            "profit": money(order_sales - order_cost),
        }
        orders.append(order)

        placed = datetime.combine(order_date, datetime.min.time(), timezone.utc).replace(hour=9)
        updated = placed + timedelta(days=int(shipping_days) if shipping_days else 1)
        for sequence, event_type, event_time, event_status in (
            (1, "order_created", placed, "Processing"),
            (2, "order_status_updated", updated, status),
        ):
            events.append(
                {
                    "event_id": "EVT-{:07d}".format((order_id - 1) * 2 + sequence),
                    "event_time": event_time.isoformat().replace("+00:00", "Z"),
                    "event_type": event_type,
                    "order_id": order_id,
                    "customer_id": customer_id,
                    "status": event_status,
                    "channel": channel,
                    "amount": float(money(order_sales)),
                }
            )

    events.sort(key=lambda event: (event["event_time"], event["event_id"]))
    write_csv(output_dir / "orders.csv", ORDERS_FIELDS, orders)
    write_csv(output_dir / "order_items.csv", ITEM_FIELDS, order_items)
    write_csv(output_dir / "customers.csv", CUSTOMER_FIELDS, customers)
    write_csv(output_dir / "products.csv", PRODUCT_FIELDS, products)
    with (output_dir / "events.jsonl").open("w", encoding="utf-8", newline="\n") as output_file:
        for event in events:
            output_file.write(json.dumps(event, sort_keys=True, separators=(",", ":")) + "\n")

    print(
        "Wrote {:,} orders, {:,} line items, {:,} customers, {} products, "
        "and {:,} events to {}".format(
            len(orders), len(order_items), len(customers), len(products), len(events), output_dir
        )
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--count", type=int, default=10_000, help="number of orders to generate")
    parser.add_argument("--seed", type=int, default=42, help="random seed for reproducibility")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "shopkart_data",
        help="destination directory (default: shopkart_data)",
    )
    args = parser.parse_args()
    if args.count < 1:
        parser.error("--count must be at least 1")
    generate(args.output_dir, args.count, args.seed)


if __name__ == "__main__":
    main()
