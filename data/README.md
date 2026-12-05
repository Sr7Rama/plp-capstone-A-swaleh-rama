# Data documentation

## Source and licence

- **Dataset:** Brazilian E-Commerce Public Dataset by Olist
- **Source:** [Kaggle dataset page](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
- **Licence:** CC BY-NC-SA 4.0 as stated on the dataset page. Attribute the source, respect the non-commercial and share-alike terms, and verify the current terms before redistribution.
- **Date accessed:** 2026-12-05
- **Observation period:** October 2016 through August 2018

The original CSV is approximately 56 MB, exceeding the requested 50 MB threshold; it is not included in this package. Download the Brazilian E-Commerce Public Dataset from the Kaggle source above, extract the Olist CSV, and save it locally as `data/olist_raw.csv` to run the notebooks. The `olist_dashboard_export.csv` included here is an aggregated, cleaned export for visualization.

## Grain and transformations

The supplied source is a flattened order-item export joined to payment rows. Consequently, an order item can occur more than once where payment data fans out. The cleaner deduplicates items by `(order_id, order_item_id)` and retains delivered orders for the revenue and delivery analysis. It produces:

- `orders_fact`: one row per delivered order item
- `products_dim`: one row per product ID
- `payments_fact`: one row per `(order_id, payment_sequential)` for delivered orders
- Dashboard export: one row per purchase month, customer state, product category, and dominant payment method, with item count, distinct order count, GMV, average delivery duration, and late-delivery rate. The dominant method is the payment method with the largest summed payment value for that order; ties are broken alphabetically. Rows with fewer than 10 distinct customers are suppressed.

The cleaned order-item GMV is `price + freight_value`. Payment values are kept separately and are not added to item GMV.

## Fields used

- `orders_fact`: `order_id`, `order_item_id`, `product_id`, `customer_key`, `customer_state`, purchase/delivery/estimate timestamps, `price`, `freight_value`, `item_total_value`, `delivery_days`, and `is_late`. The order ID remains in the local database for joins and distinct-order calculations; it is not exported.
- `products_dim`: `product_id`, normalized category, product dimensions, weight, and photo count.
- `payments_fact`: `order_id`, payment sequence/type, installment count, and payment value. It is local-only and supports payment-level analysis.
- Public dashboard dimensions/metrics: month, state, category, dominant payment type, delivered order/item counts, GMV, mean delivery days, and late-delivery rate. There are no customer/order/product identifiers.

## Ethics and privacy statement

### Fields requiring care

- `customer_id`, `customer_unique_id`, and `order_id` are linkable identifiers (the publisher's customer IDs are already pseudonymous).
- `customer_zip_code_prefix`, `customer_city`, `customer_state`, and exact order/delivery timestamps can act as quasi-identifiers when combined.
- `seller_id`, `seller_zip_code_prefix`, `seller_city`, and `seller_state` identify or narrow down sellers.
- `payment_value`, `payment_type`, `payment_installments`, `price`, and `freight_value` are transaction/financial details.

### Controls and publication

The local cleaner uses HMAC-SHA256 with a fresh random key per run (or `OLIST_HASH_SALT` if an analyst explicitly supplies one) to create a within-run `customer_key` for RFM grouping. It removes original customer IDs, customer city/zip, seller IDs/city/state/zip, and payment-level fields from `orders_fact`. Coarse customer state, purchase/delivery timestamps, and order IDs remain in the local database for analysis; payment values remain only in the local `payments_fact` table. Neither the random key nor row-level database tables are published.

Published CSV, Excel, chart, and summary outputs contain aggregated metrics only; they do not contain customer keys, order IDs, exact addresses, or individual transaction rows. The dashboard export suppresses groups with fewer than 10 distinct customers. This reduces direct identification and small-cell disclosure, but cannot eliminate every inference risk if outputs are combined with external data. Do not attempt to identify people or join these outputs to personal datasets.
