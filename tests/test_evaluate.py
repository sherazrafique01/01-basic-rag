[
  {
    "id": "q01",
    "question": "How is a late delivery defined?",
    "answerable": true,
    "expected_sources": ["fct_order_items.sql", "fct_orders.sql", "olist_data_dictionary.md"],
    "must_include": ["estimated"]
  },
  {
    "id": "q02",
    "question": "What is the grain of fct_order_items?",
    "answerable": true,
    "expected_sources": ["_facts.yml", "fct_order_items.sql", "README.md"],
    "must_include": ["order_item_id"]
  },
  {
    "id": "q03",
    "question": "How does fct_orders avoid double counting when it joins items, payments and reviews?",
    "answerable": true,
    "expected_sources": ["README.md", "fct_orders.sql"],
    "must_include": ["per order"]
  },
  {
    "id": "q04",
    "question": "What columns does fct_orders contain?",
    "answerable": true,
    "expected_sources": ["_facts.yml", "fct_orders.sql"],
    "must_include": ["review_score", "payment_value"]
  },
  {
    "id": "q05",
    "question": "Which snapshot strategy does snap_sellers use, and why?",
    "answerable": true,
    "expected_sources": ["snap_sellers.yml", "README.md"],
    "must_include": ["check", "updated_at"]
  },
  {
    "id": "q06",
    "question": "What is customer_unique_id used for?",
    "answerable": true,
    "expected_sources": ["olist_data_dictionary.md", "stg_customers.sql", "_staging_models.yml"],
    "must_include": [["person", "repeat", "real customer"]]
  },
  {
    "id": "q07",
    "question": "Which payment types appear in the order payments data?",
    "answerable": true,
    "expected_sources": ["olist_data_dictionary.md", "_staging_models.yml", "stg_order_payments.sql"],
    "must_include": ["boleto", "voucher"]
  },
  {
    "id": "q08",
    "question": "By how much did liquid clustering reduce bytes read in the benchmark?",
    "answerable": true,
    "expected_sources": ["README.md", "liquid_clustering.sql"],
    "must_include": ["95"]
  },
  {
    "id": "q09",
    "question": "What is the capital of France?",
    "answerable": false,
    "expected_sources": [],
    "must_include": []
  },
  {
    "id": "q10",
    "question": "What was Olist's total revenue in 2025?",
    "answerable": false,
    "expected_sources": [],
    "must_include": []
  }
]