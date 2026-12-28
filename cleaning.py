
from pathlib import Path
import pandas as pd

# ========== FILE PATHS ==========

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "transactions_2026-12-27.csv"
OUTPUT_DIR = BASE_DIR / "output"

OUTPUT_DIR.mkdir(exist_ok=True)

ACCEPTED_FILE = OUTPUT_DIR / "accepted_transactions.csv"
REJECTED_FILE = OUTPUT_DIR / "rejected_transactions.csv"


# ========== LOAD DATA ==========

df = pd.read_csv(DATA_FILE)

cleaned_df = df.copy()

print("========== DATA CLEANING STARTED ==========")

print("Total Rows:", len(cleaned_df))
print("Total Columns:", len(cleaned_df.columns))

print("\nOriginal Missing Values:")
print(df.isna().sum())

print("\nWorking Copy Created Successfully!")


# ========== DUPLICATE REMOVAL ==========

duplicate_count = cleaned_df.duplicated().sum()

print("\n========== DUPLICATE REMOVAL ==========")
print("Duplicate Rows Found:", duplicate_count)

cleaned_df = cleaned_df.drop_duplicates(
    keep="first"
).copy()

print("Rows After Deduplication:", len(cleaned_df))
print("Duplicate Rows Removed:", duplicate_count)


# ========== TEXT CLEANING ==========

text_columns = [
    "transaction_id",
    "transaction_date",
    "customer_email",
    "product_sku",
    "currency",
    "status"
]

for column in text_columns:
    cleaned_df[column] = cleaned_df[column].str.strip()

cleaned_df["customer_email"] = (
    cleaned_df["customer_email"].str.lower()
)

cleaned_df["currency"] = (
    cleaned_df["currency"].str.upper()
)

cleaned_df["status"] = (
    cleaned_df["status"].str.lower()
)

print("\n========== TEXT CLEANING ==========")
print("Text Cleaning Completed!")

print("\nSample Cleaned Data:")
print(cleaned_df.head())


# ========== INVALID RECORD DETECTION ==========

# Validate dates
parsed_dates = pd.to_datetime(
    cleaned_df["transaction_date"],
    format="%Y-%m-%d",
    errors="coerce"
)

invalid_dates = parsed_dates.isna()

# Validate emails
invalid_emails = ~cleaned_df["customer_email"].str.fullmatch(
    r"[^@\s]+@[^@\s]+\.[^@\s]+",
    na=False
)

# Validate product SKU
missing_sku = (
    cleaned_df["product_sku"].isna()
    | cleaned_df["product_sku"].eq("")
)

# Validate currency and status
invalid_currency = ~cleaned_df["currency"].isin(["USD"])

invalid_status = ~cleaned_df["status"].isin(
    ["completed", "refunded", "pending"]
)

print("\n========== INVALID RECORD DETECTION ==========")

print("Invalid Dates:", invalid_dates.sum())
print("Invalid Emails:", invalid_emails.sum())
print("Missing SKUs:", missing_sku.sum())
print("Invalid Currencies:", invalid_currency.sum())
print("Invalid Statuses:", invalid_status.sum())


# ========== NUMERICAL VALIDATION ==========

invalid_quantity = cleaned_df["quantity"] <= 0

negative_price = cleaned_df["unit_price"] < 0

negative_discount = cleaned_df["discount_amount"] < 0

line_total = (
    cleaned_df["quantity"] * cleaned_df["unit_price"]
)

valid_financial_rows = (
    (cleaned_df["quantity"] > 0)
    & (cleaned_df["unit_price"] >= 0)
    & (cleaned_df["discount_amount"] >= 0)
)

excessive_discount = (
    valid_financial_rows
    & (cleaned_df["discount_amount"] > line_total)
)

print("\n========== NUMERICAL VALIDATION ==========")

print("Invalid Quantities:", invalid_quantity.sum())
print("Negative Unit Prices:", negative_price.sum())
print("Negative Discounts:", negative_discount.sum())
print("Excessive Discounts:", excessive_discount.sum())


# ========== COMBINED VALIDATION ==========

invalid_records = (
    invalid_dates
    | invalid_emails
    | missing_sku
    | invalid_currency
    | invalid_status
    | invalid_quantity
    | negative_price
    | negative_discount
    | excessive_discount
)

valid_records = ~invalid_records

print("\n========== COMBINED VALIDATION ==========")

print("Total Records:", len(cleaned_df))
print("Valid Records:", valid_records.sum())
print("Invalid Records:", invalid_records.sum())

print("\nInvalid Transaction IDs:")

print(
    cleaned_df.loc[
        invalid_records, "transaction_id"
    ]
)


# ========== REJECTION REASONS ==========

validation_rules = {
    "Invalid Date": invalid_dates,
    "Invalid Email": invalid_emails,
    "Missing Product SKU": missing_sku,
    "Invalid Currency": invalid_currency,
    "Invalid Status": invalid_status,
    "Invalid Quantity": invalid_quantity,
    "Negative Unit Price": negative_price,
    "Negative Discount": negative_discount,
    "Excessive Discount": excessive_discount
}

cleaned_df["rejection_reason"] = ""

for reason, mask in validation_rules.items():

    mask = mask.fillna(False)

    cleaned_df.loc[mask, "rejection_reason"] += (
        reason + "; "
    )

cleaned_df["rejection_reason"] = (
    cleaned_df["rejection_reason"].str.rstrip("; ")
)

print("\n========== REJECTION REASONS ==========")

print(
    cleaned_df.loc[
        invalid_records,
        ["transaction_id", "rejection_reason"]
    ].to_string(index=False)
)


# ========== SEPARATE RECORDS ==========

accepted_df = cleaned_df.loc[valid_records].copy()

rejected_df = cleaned_df.loc[invalid_records].copy()

# Remove rejection reason from accepted records
accepted_df = accepted_df.drop(
    columns=["rejection_reason"]
)

print("\n========== RECORD SEPARATION ==========")

print("Accepted Records:", len(accepted_df))
print("Rejected Records:", len(rejected_df))

print(
    "All Records Accounted For:",
    len(accepted_df) + len(rejected_df) == len(cleaned_df)
)


# ========== SAVE CLEANING OUTPUTS ==========

accepted_df.to_csv(
    ACCEPTED_FILE,
    index=False
)

rejected_df.to_csv(
    REJECTED_FILE,
    index=False
)

print("\n========== CLEANING OUTPUTS ==========")

print("Accepted Transactions Saved:", ACCEPTED_FILE)
print("Rejected Transactions Saved:", REJECTED_FILE)


# ========== VERIFY CLEANING OUTPUTS ==========

saved_accepted = pd.read_csv(ACCEPTED_FILE)

saved_rejected = pd.read_csv(REJECTED_FILE)

print("\n========== OUTPUT VERIFICATION ==========")

print("Accepted File Shape:", saved_accepted.shape)
print("Rejected File Shape:", saved_rejected.shape)

print("\nAccepted Missing Values:")
print(saved_accepted.isna().sum())

print("\nRejected Records with Reasons:")

print(
    saved_rejected[
        ["transaction_id", "rejection_reason"]
    ].to_string(index=False)
)

print(
    "\nTotal Saved Records:",
    len(saved_accepted) + len(saved_rejected)
)


# ========== FINAL CLEANING CHECKS ==========

# Check record counts
assert len(saved_accepted) == 22
assert len(saved_rejected) == 9

# Check rejection reason columns
assert "rejection_reason" not in saved_accepted.columns
assert "rejection_reason" in saved_rejected.columns

# Check rejection reasons are not empty
assert saved_rejected["rejection_reason"].notna().all()

assert saved_rejected["rejection_reason"].ne("").all()

# Check accepted records contain no validation errors
assert not invalid_records.loc[accepted_df.index].any()

# Check no invalid records exist in accepted output
assert saved_accepted["quantity"].gt(0).all()
assert saved_accepted["unit_price"].ge(0).all()
assert saved_accepted["discount_amount"].ge(0).all()
assert saved_accepted["currency"].eq("USD").all()

# Check all records are accounted for
assert (
    len(saved_accepted) + len(saved_rejected)
    == len(cleaned_df)
)

# Check output files exist
assert ACCEPTED_FILE.exists()
assert REJECTED_FILE.exists()

print("\n========== FINAL CLEANING CHECKS ==========")

print("Accepted Records Check: PASSED")
print("Rejected Records Check: PASSED")
print("Rejection Reasons Check: PASSED")
print("Accepted Data Quality Check: PASSED")
print("Total Records Check: PASSED")
print("Output Files Check: PASSED")

print("\nDATA CLEANING COMPLETED SUCCESSFULLY!")
