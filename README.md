# Python Data Pipeline — Practice Project

This is a synthetic practice dataset inspired by a public Upwork brief. It is not client data.

## Goal
Build a daily CSV ingestion pipeline that validates records and loads valid rows into PostgreSQL.

## Input files
- `data/transactions_2026-12-27.csv`
- `data/transactions_2026-12-28.csv`

## Suggested validation rules
1. Required columns must exist.
2. `transaction_id` must be present and unique.
3. `transaction_date` must be a valid date.
4. `customer_email` must look like a valid email address.
5. `product_sku` must not be empty.
6. `quantity` must be an integer greater than zero.
7. `unit_price` and `discount_amount` must be numeric and non-negative.
8. `discount_amount` must not exceed `quantity * unit_price`.
9. `currency` must be `USD`.
10. `status` must be one of `completed`, `refunded`, `pending`.

## Required behavior
- Load valid rows into PostgreSQL.
- Write rejected rows to a separate CSV with a `validation_errors` column.
- Do not insert duplicate `transaction_id` values, including across daily files.
- Make repeated runs safe (idempotent).
- Log counts: read, accepted, rejected, inserted, and duplicates skipped.

## Deliverables
- Python source code
- PostgreSQL schema / table creation
- Unit tests
- Short README with setup and run instructions

## Suggested project structure
```text
python_data_pipeline/
├── data/
├── src/
│   ├── config.py
│   ├── validation.py
│   ├── loader.py
│   └── pipeline.py
├── tests/
├── rejected/
├── requirements.txt
└── README.md
```

## Practice sequence
Start with schema and validation. Do not connect to PostgreSQL until the validation tests pass.
