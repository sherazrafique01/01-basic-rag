# Olist e-commerce data dictionary

The Brazilian E-Commerce Public Dataset by Olist holds about 100,000 orders placed between 2016 and 2018 on the Olist marketplace, which connects small sellers to large Brazilian marketplaces. It comes as 9 CSV files. Each order can have several items, several payments and a review. Each item is sold by one seller and delivered to one customer.

## How the tables join

- `orders.customer_id` joins to `customers.customer_id` (one customer row per order).
- `order_items.order_id` joins to `orders.order_id` (one or more items per order).
- `order_items.product_id` joins to `products.product_id`.
- `order_items.seller_id` joins to `sellers.seller_id`.
- `order_payments.order_id` joins to `orders.order_id` (one or more payments per order).
- `order_reviews.order_id` joins to `orders.order_id` (usually one review per order, a few orders have more).
- `products.product_category_name` joins to `product_category_name_translation.product_category_name`.
- Zip code prefixes in customers and sellers can be matched to `geolocation.geolocation_zip_code_prefix`, which has many rows per prefix.

## orders (olist_orders_dataset.csv)

One row per order. This is the core table.

| Column | Meaning |
| --- | --- |
| order_id | Unique order identifier |
| customer_id | Key to the customers table. Each order has its own customer_id |
| order_status | delivered, shipped, canceled, unavailable, invoiced, processing, created or approved |
| order_purchase_timestamp | When the customer placed the order |
| order_approved_at | When the payment was approved |
| order_delivered_carrier_date | When the seller handed the order to the logistics carrier |
| order_delivered_customer_date | When the customer actually received the order |
| order_estimated_delivery_date | Delivery date promised to the customer at purchase time |

An order is delivered late when order_delivered_customer_date is after order_estimated_delivery_date.

## order_items (olist_order_items_dataset.csv)

One row per item in an order. The grain is order_id + order_item_id.

| Column | Meaning |
| --- | --- |
| order_id | Key to orders |
| order_item_id | Sequence number of the item inside the order (1, 2, 3...) |
| product_id | Key to products |
| seller_id | Key to sellers |
| shipping_limit_date | Deadline for the seller to hand the item to the carrier |
| price | Item price in Brazilian reais |
| freight_value | Freight cost for the item. When an order has several items, freight is split across them |

An item is shipped late by the seller when the carrier date is after shipping_limit_date.

## order_payments (olist_order_payments_dataset.csv)

One row per payment. An order can be paid with several methods, for example a voucher plus a credit card.

| Column | Meaning |
| --- | --- |
| order_id | Key to orders |
| payment_sequential | Sequence number of the payment within the order |
| payment_type | credit_card, boleto, voucher, debit_card or not_defined |
| payment_installments | Number of instalments chosen by the customer |
| payment_value | Amount paid in this payment |

## order_reviews (olist_order_reviews_dataset.csv)

Customer satisfaction surveys sent after delivery or after the estimated delivery date.

| Column | Meaning |
| --- | --- |
| review_id | Review identifier |
| order_id | Key to orders |
| review_score | 1 to 5 stars |
| review_comment_title | Optional title, in Portuguese |
| review_comment_message | Optional comment, in Portuguese |
| review_creation_date | When the survey was sent |
| review_answer_timestamp | When the customer answered |

## customers (olist_customers_dataset.csv)

| Column | Meaning |
| --- | --- |
| customer_id | Key used by orders; one per order |
| customer_unique_id | The real customer. Use it to find repeat customers |
| customer_zip_code_prefix | First five digits of the zip code |
| customer_city | City |
| customer_state | Two-letter state code, for example SP or RJ |

## sellers (olist_sellers_dataset.csv)

| Column | Meaning |
| --- | --- |
| seller_id | Seller identifier |
| seller_zip_code_prefix | First five digits of the zip code |
| seller_city | City |
| seller_state | Two-letter state code |

## products (olist_products_dataset.csv)

| Column | Meaning |
| --- | --- |
| product_id | Product identifier |
| product_category_name | Category name in Portuguese |
| product_name_lenght | Number of characters in the product name (the column name is misspelled in the source) |
| product_description_lenght | Number of characters in the description (also misspelled) |
| product_photos_qty | Number of photos |
| product_weight_g | Weight in grams |
| product_length_cm, product_height_cm, product_width_cm | Package dimensions in centimetres |

## product_category_name_translation (product_category_name_translation.csv)

Maps product_category_name (Portuguese) to product_category_name_english.

## geolocation (olist_geolocation_dataset.csv)

Latitude and longitude for Brazilian zip code prefixes. There are many rows per prefix, so deduplicate before joining.

| Column | Meaning |
| --- | --- |
| geolocation_zip_code_prefix | First five digits of the zip code |
| geolocation_lat, geolocation_lng | Coordinates |
| geolocation_city | City |
| geolocation_state | State |

## Brazilian states and regions

Brazil has 26 states plus the Federal District (DF), grouped into five regions: North, Northeast, Central-West, Southeast and South. SP (São Paulo) is in the Southeast and holds most of the sellers; RJ is Rio de Janeiro, also in the Southeast.