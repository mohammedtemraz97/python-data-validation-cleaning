
from pathlib import Path
import pandas as pd

# ==========================================
# FILE PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

DATA_FILE = BASE_DIR / "data" / "transactions_2026-12-27.csv"

OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

SUMMARY_FILE = OUTPUT_DIR / "validation_report.csv"
DETAILS_FILE = OUTPUT_DIR / "validation_details.csv"


# ==========================================
# 1. LOAD DATA & DATASET OVERVIEW
# ==========================================

df = pd.read_csv(DATA_FILE)

print("\n========== DATASET OVERVIEW ==========")

print("Dataset Shape:", df.shape)

print("\nColumn Names:")
print(df.columns.tolist())

print("\nFirst 5 Rows:")
print(df.head())

print("\nOriginal Data Types:")
print(df.dtypes)

print("\nOriginal Missing Values:")
print(df.isna().sum())


# ==========================================
# 2. DATA PROFILING
# ==========================================

print("\n========== DATA PROFILING ==========")

print("\nNumerical Statistics:")
print(df.describe())

print("\nText Statistics:")
print(df.describe(include="object"))

print("\nUnique Values:")
print(df.nunique())

print("\nCurrency Values:")
print(df["currency"].unique())

print("\nStatus Values:")
print(df["status"].unique())


# ==========================================
# 3. DATE TYPE CONVERSION
# ==========================================

print("\n========== DATE TYPE CONVERSION ==========")

# Preserve original dates for error reporting
original_transaction_dates = df["transaction_date"].copy()

# Preserve original missing values before conversion
original_missing_values = df.isna().sum()

# Convert transaction dates
df["transaction_date"] = pd.to_datetime(
    df["transaction_date"],
    format="%Y-%m-%d",
    errors="coerce"
)

# Invalid dates are non-missing original values
# that could not be converted
invalid_dates = (
    df["transaction_date"].isna()
    & original_transaction_dates.notna()
)

print("\nUpdated Data Type:")
print(df["transaction_date"].dtype)

print("\nInvalid Date Records:")
print(df.loc[
    invalid_dates,
    ["transaction_id"]
].assign(
    original_date=original_transaction_dates[invalid_dates]
))


# ==========================================
# 4. NUMERICAL VALIDATION
# ==========================================

print("\n========== NUMERICAL VALIDATION ==========")

# Quantity validation
invalid_quantity = df["quantity"] <= 0

print("\nInvalid Quantity Records:")
print(df.loc[
    invalid_quantity,
    ["transaction_id", "quantity"]
])

# Unit price validation
negative_price = df["unit_price"] < 0

print("\nNegative Unit Price Records:")
print(df.loc[
    negative_price,
    ["transaction_id", "unit_price"]
])

# Discount validation
negative_discount = df["discount_amount"] < 0

print("\nNegative Discount Records:")
print(df.loc[
    negative_discount,
    ["transaction_id", "discount_amount"]
])

# Calculate line total
line_total = df["quantity"] * df["unit_price"]

# Only validate excessive discounts when
# quantity, price and discount are valid
valid_financial_rows = (
    (df["quantity"] > 0)
    & (df["unit_price"] >= 0)
    & (df["discount_amount"] >= 0)
)

excessive_discount = (
    valid_financial_rows
    & (df["discount_amount"] > line_total)
)

print("\nExcessive Discount Records:")
print(df.loc[
    excessive_discount,
    [
        "transaction_id",
        "quantity",
        "unit_price",
        "discount_amount"
    ]
])


# ==========================================
# 5. DUPLICATE VALIDATION
# ==========================================

print("\n========== DUPLICATE VALIDATION ==========")

duplicate_ids = df["transaction_id"].duplicated(keep=False)

print("\nDuplicate Transaction Records:")
print(df.loc[
    duplicate_ids,
    ["transaction_id"]
])

print("\nFull Duplicate Transaction Records:")
print(df.loc[duplicate_ids])

duplicate_extra_rows = df["transaction_id"].duplicated(
    keep="first"
)

print("\nTotal Extra Transaction ID Rows:")
print(duplicate_extra_rows.sum())

exact_duplicates = df.duplicated(keep=False)

print("\nExact Duplicate Rows:")
print(df.loc[exact_duplicates])

print("\nTotal Extra Exact Duplicate Rows:")
print(df.duplicated().sum())


# ==========================================
# 6. DATE VALIDATION
# ==========================================

print("\n========== DATE VALIDATION ==========")

print("\nInvalid Date Records:")
print(df.loc[
    invalid_dates,
    ["transaction_id"]
].assign(
    original_date=original_transaction_dates[invalid_dates]
))


# ==========================================
# 7. EMAIL VALIDATION
# ==========================================

print("\n========== EMAIL VALIDATION ==========")

valid_email_format = (
    df["customer_email"]
    .astype("string")
    .str.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+",
        na=False
    )
)

invalid_email = ~valid_email_format

print("\nInvalid Email Records:")
print(df.loc[
    invalid_email,
    ["transaction_id", "customer_email"]
])


# ==========================================
# 8. PRODUCT SKU VALIDATION
# ==========================================

print("\n========== PRODUCT SKU VALIDATION ==========")

missing_sku = df["product_sku"].isna()

print("\nMissing Product SKU Records:")
print(df.loc[
    missing_sku,
    ["transaction_id", "product_sku"]
])


# ==========================================
# 9. CURRENCY VALIDATION
# ==========================================

print("\n========== CURRENCY VALIDATION ==========")

invalid_currency = ~df["currency"].isin(["USD"])

print("\nInvalid Currency Records:")
print(df.loc[
    invalid_currency,
    ["transaction_id", "currency"]
])


# ==========================================
# 10. STATUS VALIDATION
# ==========================================

print("\n========== STATUS VALIDATION ==========")

valid_statuses = [
    "completed",
    "refunded",
    "pending"
]

invalid_status = ~df["status"].isin(valid_statuses)

print("\nInvalid Status Records:")
print(df.loc[
    invalid_status,
    ["transaction_id", "status"]
])


# ==========================================
# 11. EMPTY TEXT VALIDATION
# ==========================================

print("\n========== EMPTY TEXT VALIDATION ==========")

text_columns = [
    column
    for column in df.columns
    if pd.api.types.is_string_dtype(df[column])
]

empty_text = pd.DataFrame({
    column: (
        df[column]
        .astype("string")
        .str.strip()
        .eq("")
        .fillna(False)
    )
    for column in text_columns
})

print("\nEmpty Text Values:")
print(empty_text.sum())

print("\nRows Containing Empty Text:")
print(df.loc[
    empty_text.any(axis=1)
])


# ==========================================
# 12. WHITESPACE VALIDATION
# ==========================================

print("\n========== WHITESPACE VALIDATION ==========")

whitespace_issues = {}

whitespace_masks = {}

for column in text_columns:

    mask = (
        df[column].notna()
        & df[column].ne(df[column].str.strip())
    )

    whitespace_masks[column] = mask
    whitespace_issues[column] = mask.sum()

print("\nWhitespace Issues:")
print(pd.Series(whitespace_issues))


# ==========================================
# 13. REQUIRED FIELDS VALIDATION
# ==========================================

print("\n========== REQUIRED FIELDS VALIDATION ==========")

required_columns = [
    "transaction_id",
    "transaction_date",
    "customer_email",
    "product_sku",
    "quantity",
    "unit_price",
    "currency",
    "status"
]

missing_required = df[required_columns].isna()

print("\nMissing Required Values:")
print(missing_required.sum())

print("\nRows With Missing Required Values:")
print(df.loc[
    missing_required.any(axis=1),
    required_columns
])

print("\nMissing Required Fields Details:")

for column in required_columns:

    missing_rows = df.loc[
        missing_required[column],
        ["transaction_id", column]
    ]

    if not missing_rows.empty:
        print(f"\nColumn: {column}")
        print(missing_rows)


# ==========================================
# 14. DATA TYPE VALIDATION
# ==========================================

print("\n========== DATA TYPE VALIDATION ==========")

expected_types = {
    "transaction_id": "object",
    "transaction_date": "datetime",
    "customer_email": "object",
    "product_sku": "object",
    "quantity": "numeric",
    "unit_price": "numeric",
    "discount_amount": "numeric",
    "currency": "object",
    "status": "object"
}

data_type_results = {}

for column, expected_type in expected_types.items():

    actual_type = df[column].dtype

    if expected_type == "numeric":

        is_valid = pd.api.types.is_numeric_dtype(
            df[column]
        )

    elif expected_type == "datetime":

        is_valid = pd.api.types.is_datetime64_any_dtype(
            df[column]
        )

    else:

        is_valid = pd.api.types.is_string_dtype(
            df[column]
        )

    data_type_results[column] = is_valid

    print(
        f"{column}: Expected={expected_type}, "
        f"Actual={actual_type}, "
        f"Valid={is_valid}"
    )


# ==========================================
# 15. FINAL VALIDATION SUMMARY
# ==========================================

print("\n========== VALIDATION SUMMARY ==========")

validation_summary = {
    "Invalid Dates": invalid_dates.sum(),
    "Invalid Emails": invalid_email.sum(),
    "Missing Product SKUs": missing_sku.sum(),
    "Invalid Currencies": invalid_currency.sum(),
    "Invalid Statuses": invalid_status.sum(),
    "Invalid Quantities": invalid_quantity.sum(),
    "Negative Unit Prices": negative_price.sum(),
    "Negative Discounts": negative_discount.sum(),
    "Excessive Discounts": excessive_discount.sum(),
    "Duplicate Transaction ID Rows": duplicate_extra_rows.sum(),
    "Exact Duplicate Rows": df.duplicated().sum(),
    "Empty Text Values": empty_text.sum().sum(),
    "Whitespace Issues": sum(whitespace_issues.values()),
    "Missing Required Values": missing_required.sum().sum(),
    "Data Type Mismatches": sum(
        not result for result in data_type_results.values()
    )
}

for check_name, count in validation_summary.items():
    print(f"{check_name}: {count}")

print("\nTotal Validation Issues Across Checks:")
print(sum(validation_summary.values()))

print("\n========== VALIDATION COMPLETED ==========")


# ==========================================
# 16. DETAILED VALIDATION REPORT
# ==========================================

validation_details = []


def add_validation_details(mask, issue_type, value_column=None,
                           fixed_value=None):

    for index, row in df.loc[mask].iterrows():

        if value_column is not None:
            issue_value = value_column.loc[index]

        else:
            issue_value = fixed_value

        validation_details.append({
            "transaction_id": row["transaction_id"],
            "issue_type": issue_type,
            "issue_value": issue_value
        })


# Invalid Emails
add_validation_details(
    invalid_email,
    "Invalid Email",
    value_column=df["customer_email"]
)

# Missing Product SKUs
add_validation_details(
    missing_sku,
    "Missing Product SKU",
    fixed_value="Missing"
)

# Invalid Currencies
add_validation_details(
    invalid_currency,
    "Invalid Currency",
    value_column=df["currency"]
)

# Invalid Statuses
add_validation_details(
    invalid_status,
    "Invalid Status",
    value_column=df["status"]
)

# Invalid Quantities
add_validation_details(
    invalid_quantity,
    "Invalid Quantity",
    value_column=df["quantity"]
)

# Negative Unit Prices
add_validation_details(
    negative_price,
    "Negative Unit Price",
    value_column=df["unit_price"]
)

# Negative Discounts
add_validation_details(
    negative_discount,
    "Negative Discount",
    value_column=df["discount_amount"]
)

# Excessive Discounts
add_validation_details(
    excessive_discount,
    "Excessive Discount",
    value_column=df["discount_amount"]
)

# Invalid Dates: preserve original values
add_validation_details(
    invalid_dates,
    "Invalid Date",
    value_column=original_transaction_dates
)

# Duplicate Transaction IDs: report only extra rows
add_validation_details(
    duplicate_extra_rows,
    "Duplicate Transaction ID",
    value_column=df["transaction_id"]
)

# Empty Text Values
for column in text_columns:
    add_validation_details(
        empty_text[column],
        f"Empty Text: {column}",
        fixed_value="Empty"
    )

# Whitespace Issues
for column in text_columns:
    add_validation_details(
        whitespace_masks[column],
        f"Whitespace: {column}",
        value_column=df[column]
    )


details_df = pd.DataFrame(
    validation_details,
    columns=[
        "transaction_id",
        "issue_type",
        "issue_value"
    ]
)

print("\n========== DETAILED VALIDATION REPORT ==========")
print(details_df)

print("\nTotal Detailed Issues:", len(details_df))


# ==========================================
# 17. SAVE VALIDATION REPORTS
# ==========================================

print("\n========== SAVING VALIDATION REPORTS ==========")

summary_df = pd.DataFrame(
    list(validation_summary.items()),
    columns=["Validation Check", "Issue Count"]
)

summary_df.to_csv(
    SUMMARY_FILE,
    index=False
)

details_df.to_csv(
    DETAILS_FILE,
    index=False
)

print("\nValidation Summary Saved Successfully!")
print("Validation Details Saved Successfully!")
print("Summary File:", SUMMARY_FILE)
print("Details File:", DETAILS_FILE)


# Verify saved reports
saved_summary = pd.read_csv(SUMMARY_FILE)
saved_details = pd.read_csv(DETAILS_FILE)

print("\nSaved Summary Shape:", saved_summary.shape)
print("Saved Details Shape:", saved_details.shape)

# Verify report dimensions and contents after CSV round-trip
assert saved_summary.shape == summary_df.shape
assert saved_details.shape == details_df.shape

assert saved_summary.to_dict("records") == summary_df.to_dict("records")

assert (
    saved_details.fillna("").astype("string").values.tolist()
    == details_df.fillna("").astype("string").values.tolist()
)

print("\nValidation Reports Verification: PASSED")

print("\nSUMMARY REPORT:")
print(saved_summary)

print("\nDETAILS REPORT:")
print(saved_details)


# ==========================================
# 18. MISSING VALUES AFTER TRANSFORMATION
# ==========================================

print("\n========== MISSING VALUES AFTER TRANSFORMATION ==========")

print("\nOriginal Missing Values:")
print(original_missing_values)

print("\nMissing Values After Transformation:")
print(df.isna().sum())

print("\nRows With Missing Values:")
print(df.loc[
    df.isna().any(axis=1)
])


# ==========================================
# 19. FINAL DATA VALIDATION STATUS
# ==========================================

print("\n========== FINAL DATA VALIDATION STATUS ==========")

print("Total Rows:", len(df))
print("Total Columns:", len(df.columns))

print(
    "Invalid Dates:",
    invalid_dates.sum()
)

print(
    "Missing Values After Transformation:",
    df.isna().sum().sum()
)

print(
    "Data Type Mismatches:",
    sum(not result for result in data_type_results.values())
)

print("\nDATA VALIDATION PIPELINE COMPLETED!")
