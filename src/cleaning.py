"""Cleaning and normalization for the flattened Olist order-item export."""

from __future__ import annotations

import hashlib
import hmac
import os
import secrets

import pandas as pd


DATE_COLUMNS = (
    "shipping_limit_date",
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date",
)

PRODUCT_COLUMNS = (
    "product_id",
    "product_category_name",
    "product_name_lenght",
    "product_description_lenght",
    "product_weight_g",
    "product_length_cm",
    "product_height_cm",
    "product_width_cm",
    "product_photos_qty",
)

PAYMENT_COLUMNS = (
    "order_id",
    "payment_sequential",
    "payment_type",
    "payment_installments",
    "payment_value",
)

REQUIRED_COLUMNS = {
    "order_id",
    "order_item_id",
    "customer_unique_id",
    "customer_city",
    "customer_state",
    "product_id",
    "product_category_name",
    "seller_city",
    "seller_state",
    "payment_sequential",
    "payment_type",
    "payment_installments",
    "payment_value",
    "price",
    "freight_value",
    "order_status",
    "order_purchase_timestamp",
    "order_delivered_customer_date",
    "order_estimated_delivery_date",
}


def _pseudonymize(value: object, salt: str) -> object:
    if pd.isna(value):
        return pd.NA
    digest = hmac.new(
        salt.encode("utf-8"), str(value).encode("utf-8"), hashlib.sha256
    ).hexdigest()
    return digest[:16]


def clean_olist_data(
    df: pd.DataFrame, *, salt: str | None = None
) -> tuple[dict[str, pd.DataFrame], list[str]]:
    """Return normalized analytical tables and a human-readable cleaning log.

    The input is the flattened Olist export. `orders_fact` is at delivered
    order-item grain, `products_dim` is at product grain, and `payments_fact`
    is at order-payment grain. The payment and item tables are deduplicated
    independently to avoid multiplying either grain during source joins.
    """
    missing = sorted(REQUIRED_COLUMNS.difference(df.columns))
    if missing:
        raise ValueError(f"Missing required Olist columns: {', '.join(missing)}")

    salt = salt or os.environ.get("OLIST_HASH_SALT") or secrets.token_hex(32)
    source = df.copy()
    log: list[str] = [
        f"Loaded {len(source):,} rows and {source.shape[1]:,} columns."
    ]

    if "Unnamed: 0" in source.columns:
        source = source.drop(columns=["Unnamed: 0"])
        log.append("Removed the redundant CSV index column.")

    duplicate_items = int(source.duplicated(["order_id", "order_item_id"]).sum())
    items = source.drop_duplicates(["order_id", "order_item_id"], keep="first").copy()
    log.append(
        f"Removed {duplicate_items:,} repeated order-item rows; "
        f"{len(items):,} unique order items remain."
    )

    delivered_mask = items["order_status"].eq("delivered")
    delivered_ids = set(items.loc[delivered_mask, "order_id"])
    excluded = int((~delivered_mask).sum())
    items = items.loc[delivered_mask].copy()
    log.append(
        f"Excluded {excluded:,} non-delivered order items; "
        f"retained {len(items):,} delivered order items."
    )

    for column in DATE_COLUMNS:
        if column in items.columns:
            items[column] = pd.to_datetime(items[column], errors="coerce")

    for column in ("price", "freight_value"):
        items[column] = pd.to_numeric(items[column], errors="coerce")

    for column in ("customer_city", "seller_city"):
        items[column] = items[column].astype("string").str.strip().str.title()
    for column in ("customer_state", "seller_state"):
        items[column] = items[column].astype("string").str.strip().str.upper()
    items["product_category_name"] = (
        items["product_category_name"]
        .astype("string")
        .str.strip()
        .str.lower()
        .replace("", pd.NA)
        .fillna("unknown")
    )
    log.append("Parsed dates, coerced monetary values, and standardized text fields.")

    items["customer_key"] = items["customer_unique_id"].map(
        lambda value: _pseudonymize(value, salt)
    ).astype("string")
    items["item_total_value"] = (items["price"] + items["freight_value"]).round(2)
    items["delivery_days"] = (
        items["order_delivered_customer_date"] - items["order_purchase_timestamp"]
    ).dt.total_seconds().div(86400).round(2)
    late = (
        items["order_delivered_customer_date"]
        > items["order_estimated_delivery_date"]
    )
    missing_delivery_dates = (
        items["order_delivered_customer_date"].isna()
        | items["order_estimated_delivery_date"].isna()
    )
    items["is_late"] = late.mask(missing_delivery_dates, pd.NA).astype("Int64")
    log.append("Added item GMV, delivery duration, and nullable late-delivery flag.")

    product_columns = [column for column in PRODUCT_COLUMNS if column in items.columns]
    products_dim = (
        items[product_columns]
        .drop_duplicates("product_id", keep="first")
        .reset_index(drop=True)
    )

    payments_source = source.loc[source["order_id"].isin(delivered_ids)].copy()
    payments_fact = payments_source[list(PAYMENT_COLUMNS)].drop_duplicates(
        ["order_id", "payment_sequential"], keep="first"
    )
    payments_fact = payments_fact.reset_index(drop=True)

    sensitive_columns = {
        "customer_unique_id",
        "customer_id",
        "customer_zip_code_prefix",
        "customer_city",
        "seller_id",
        "seller_zip_code_prefix",
        "seller_city",
        "seller_state",
        "payment_type",
        "payment_sequential",
        "payment_installments",
        "payment_value",
    }
    product_attributes = set(PRODUCT_COLUMNS).difference({"product_id"})
    orders_fact = items.drop(
        columns=[
            column
            for column in sensitive_columns | product_attributes
            if column in items.columns
        ]
    ).reset_index(drop=True)
    log.append(
        "Pseudonymized customer IDs with HMAC-SHA256 and removed direct "
        "customer/seller IDs and postal-code prefixes from analytical item data."
    )
    log.append(
        "Created orders_fact "
        f"({len(orders_fact):,} rows), products_dim "
        f"({len(products_dim):,} rows), and payments_fact "
        f"({len(payments_fact):,} rows)."
    )

    tables = {
        "orders_fact": orders_fact,
        "products_dim": products_dim,
        "payments_fact": payments_fact,
    }
    return tables, log
