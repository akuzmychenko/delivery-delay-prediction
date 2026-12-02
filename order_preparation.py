"""Shared, deterministic preparation for the development and test periods."""

import csv
from datetime import datetime

import pandas as pd


ORDER_ID = "Order Id"
ITEM_ID = "Order Item Id"
ORDER_DATE = "order date (DateOrders)"
SHIPPING_DATE = "shipping date (DateOrders)"
QUANTITY = "Order Item Quantity"
CATEGORY = "Category Name"
MARKET = "Market"
REGION = "Order Region"
PLANNED_DAYS = "Days for shipment (scheduled)"
REAL_DAYS = "Days for shipping (real)"
SHIPPING_MODE = "Shipping Mode"
DELIVERY_STATUS = "Delivery Status"
ORDER_STATUS = "Order Status"
TARGET = "Late_delivery_risk"


def read_order_items(source_path, date_format, *, start_inclusive=None, end_exclusive=None):
    """Select a period by order date before extracting approved columns."""
    fields = [
        ORDER_ID, ITEM_ID, ORDER_DATE, SHIPPING_DATE, QUANTITY, CATEGORY, MARKET, REGION,
        PLANNED_DAYS, REAL_DAYS, SHIPPING_MODE, DELIVERY_STATUS, ORDER_STATUS, TARGET,
    ]
    records = []
    skipped_count = 0
    with source_path.open(encoding="latin-1", newline="") as source:
        reader = csv.reader(source)
        columns = next(reader)
        indices = {name: columns.index(name) for name in fields}
        for row in reader:
            ordered_at = datetime.strptime(row[indices[ORDER_DATE]], date_format)
            before_start = start_inclusive is not None and ordered_at < start_inclusive
            at_or_after_end = end_exclusive is not None and ordered_at >= end_exclusive
            if before_start or at_or_after_end:
                skipped_count += 1
                continue
            records.append([ordered_at if name == ORDER_DATE else row[indices[name]] for name in fields])

    items = pd.DataFrame(records, columns=fields)
    if items.empty:
        raise ValueError("There are no order lines in the selected period.")
    for field in [ORDER_ID, ITEM_ID, QUANTITY, PLANNED_DAYS, REAL_DAYS, TARGET]:
        items[field] = pd.to_numeric(items[field], errors="raise").astype("Int64")
    items[SHIPPING_DATE] = pd.to_datetime(items[SHIPPING_DATE], format=date_format)
    for field in [CATEGORY, MARKET, REGION, DELIVERY_STATUS, ORDER_STATUS, SHIPPING_MODE]:
        items[field] = items[field].astype("string").str.strip().replace("", pd.NA)

    required = [ORDER_ID, ITEM_ID, ORDER_DATE, QUANTITY, DELIVERY_STATUS, ORDER_STATUS]
    if items[required].isna().any().any():
        raise ValueError("A required order, item, quantity or status field is missing.")
    if items[QUANTITY].le(0).any():
        raise ValueError("An order line has a non-positive quantity.")

    source_count = len(items)
    items = items.drop_duplicates()
    if items[ITEM_ID].duplicated().any():
        raise ValueError("Conflicting rows share an order item ID.")
    return items, skipped_count, source_count - len(items)


def order_headers(items):
    """Check that the header and outcome agree across all lines of each order."""
    fields = [
        ORDER_DATE, SHIPPING_DATE, MARKET, REGION, PLANNED_DAYS, REAL_DAYS, SHIPPING_MODE,
        DELIVERY_STATUS, ORDER_STATUS, TARGET,
    ]
    grouped = items.groupby(ORDER_ID, sort=False)[fields]
    conflicts = grouped.nunique(dropna=False).gt(1)
    if conflicts.any().any():
        columns = ", ".join(conflicts.columns[conflicts.any()])
        raise ValueError(f"Order-level fields disagree between order lines: {columns}")
    return grouped.first()


def cancelled_orders(headers):
    """Recognize cancellation in either source status."""
    return (
        headers[DELIVERY_STATUS].str.casefold().eq("shipping canceled")
        | headers[ORDER_STATUS].str.casefold().eq("canceled")
    )


def build_order_features(items, included):
    """Validate labels and aggregate the already eligible orders."""
    if included[[REAL_DAYS, PLANNED_DAYS, TARGET]].isna().any().any():
        raise ValueError("An eligible order is missing shipping days or its source label.")
    if included[SHIPPING_DATE].lt(included[ORDER_DATE]).any() or included[PLANNED_DAYS].lt(0).any():
        raise ValueError("An eligible order has an invalid shipping timestamp or plan.")

    measured_days = (included[SHIPPING_DATE].dt.normalize() - included[ORDER_DATE].dt.normalize()).dt.days
    expected_label = included[REAL_DAYS].gt(included[PLANNED_DAYS]).astype("Int64")
    if not measured_days.eq(included[REAL_DAYS]).all() or not expected_label.eq(included[TARGET]).all():
        raise ValueError("The observed shipping dates or label do not match the DataCo definition.")

    selected_items = items.loc[items[ORDER_ID].isin(included.index)]
    basket_size = selected_items.groupby(ORDER_ID, sort=False).agg(
        item_count=(ITEM_ID, "size"), total_quantity=(QUANTITY, "sum")
    )
    categories = selected_items[[ORDER_ID, CATEGORY]].dropna().drop_duplicates().sort_values(CATEGORY)
    if categories[CATEGORY].str.contains("|", regex=False).any():
        raise ValueError("A category name contains the basket separator.")
    groups = categories.groupby(ORDER_ID)[CATEGORY]
    orders = included[[ORDER_DATE, SHIPPING_DATE, TARGET, MARKET, REGION, PLANNED_DAYS]].join(basket_size)
    orders["category_count"] = groups.size().reindex(orders.index, fill_value=0)
    orders["basket_categories"] = groups.agg("|".join).reindex(orders.index, fill_value="")
    orders["order_month"] = orders[ORDER_DATE].dt.month
    orders["order_weekday"] = orders[ORDER_DATE].dt.dayofweek
    orders = orders.rename(columns={
        ORDER_DATE: "order_at",
        SHIPPING_DATE: "label_available_at",
        TARGET: "is_late",
        MARKET: "market",
        REGION: "order_region",
        PLANNED_DAYS: "planned_shipping_days",
    })
    orders.index.name = "order_id"
    return orders.reset_index().sort_values(["order_at", "order_id"], ignore_index=True)
