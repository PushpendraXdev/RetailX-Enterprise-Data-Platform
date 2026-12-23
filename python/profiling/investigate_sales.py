
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "reports" / "profiling"

OUT.mkdir(parents=True, exist_ok=True)

issues = []

# Load master data
customers = set(pd.read_csv(RAW / "customers.csv")["customer_id"].dropna())
products = set(pd.read_csv(RAW / "products.csv")["product_id"].dropna())
stores = set(pd.read_csv(RAW / "stores.csv")["store_id"].dropna())

valid_payments = {"UPI", "Card", "Cash", "NetBanking"}
valid_channels = {"Store", "Web", "Mobile"}


def record_issue(file_name, issue, count, impact):
    if count > 0:
        issues.append({
            "file_name": file_name,
            "issue": issue,
            "record_count": int(count),
            "business_impact": impact
        })


sales_files = sorted(RAW.glob("sales_*.csv"))

all_sales = []

for file in sales_files:
    df = pd.read_csv(file)
    df["_source_file"] = file.name

    # Normalize fields for checks
    for col in ["quantity", "unit_price", "discount_pct",
                "gross_amount", "net_amount"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    all_sales.append(df)

    # Exact duplicate rows
    record_issue(
        file.name,
        "EXACT_DUPLICATE_ROWS",
        df.duplicated(subset=df.columns.drop("_source_file")).sum(),
        "Duplicate records may inflate sales and revenue."
    )

    # Invalid dates (dictionary format: DD/MM/YYYY)
    dates = pd.to_datetime(
        df["transaction_ts"],
        format="%Y-%m-%d %H:%M:%S",
        errors="coerce"
    )
    record_issue(
        file.name,
        "INVALID_TRANSACTION_DATE",
        dates.isna().sum(),
        "Invalid dates cannot be assigned to a valid reporting period."
    )

    # Missing fields
    for col in ["transaction_id", "transaction_ts", "store_id",
                "product_id", "quantity", "unit_price",
                "discount_pct", "payment_method", "channel"]:
        record_issue(
            file.name,
            f"MISSING_{col.upper()}",
            df[col].isna().sum(),
            f"Missing {col} may prevent reliable processing."
        )

    # Business key duplicates
    record_issue(
        file.name,
        "DUPLICATE_TRANSACTION_ID",
        df["transaction_id"].duplicated(keep=False).sum(),
        "Repeated transaction IDs may cause double counting."
    )

    # Numeric and domain validations
    record_issue(
        file.name, "INVALID_QUANTITY",
        (df["quantity"].isna() | (df["quantity"] <= 0)).sum(),
        "Quantity must be a positive number."
    )

    record_issue(
        file.name, "INVALID_UNIT_PRICE",
        (df["unit_price"].isna() | (df["unit_price"] < 0)).sum(),
        "Unit price must be non-negative."
    )

    record_issue(
        file.name, "INVALID_DISCOUNT",
        (df["discount_pct"].isna() |
         ~df["discount_pct"].between(0, 1)).sum(),
        "Discount percentage must be between 0 and 1."
    )

    record_issue(
        file.name, "INVALID_PAYMENT_METHOD",
        (~df["payment_method"].isin(valid_payments)).sum(),
        "Payment method is outside the allowed domain."
    )

    record_issue(
        file.name, "INVALID_CHANNEL",
        (~df["channel"].isin(valid_channels)).sum(),
        "Channel is outside the allowed domain."
    )

    # Amount reconciliation (rounding tolerance: 0.02)
    expected_gross = df["quantity"] * df["unit_price"]
    expected_net = expected_gross * (1 - df["discount_pct"])

    gross_mismatch = (
        (df["gross_amount"] - expected_gross).abs() > 0.02
    )
    net_mismatch = (
        (df["net_amount"] - expected_net).abs() > 0.02
    )

    record_issue(
        file.name, "GROSS_AMOUNT_MISMATCH",
        gross_mismatch.sum(),
        "Gross sales amount does not match quantity multiplied by price."
    )

    record_issue(
        file.name, "NET_AMOUNT_MISMATCH",
        net_mismatch.sum(),
        "Net sales amount does not match discount calculation."
    )

    # Referential integrity checks
    record_issue(
        file.name, "UNKNOWN_CUSTOMER_ID",
        (~df["customer_id"].isin(customers) &
         df["customer_id"].notna()).sum(),
        "Customer reference is missing from the customer master."
    )

    record_issue(
        file.name, "UNKNOWN_PRODUCT_ID",
        (~df["product_id"].isin(products) &
         df["product_id"].notna()).sum(),
        "Product reference is missing from the product master."
    )

    record_issue(
        file.name, "UNKNOWN_STORE_ID",
        (~df["store_id"].isin(stores) &
         df["store_id"].notna()).sum(),
        "Store reference is missing from the store master."
    )


# Consolidated sales data
sales = pd.concat(all_sales, ignore_index=True)

# Cross-file duplicate transaction IDs
record_issue(
    "ALL_SALES_FILES",
    "CROSS_FILE_DUPLICATE_TRANSACTION_ID",
    sales["transaction_id"].duplicated(keep=False).sum(),
    "Transaction IDs repeated across files may cause double counting."
)

# Save report
report = pd.DataFrame(issues)

if not report.empty:
    report = report.sort_values(
        ["issue", "record_count"],
        ascending=[True, False]
    )

report.to_csv(OUT / "sales_quality_issues.csv", index=False)

print("\n========== SALES QUALITY INVESTIGATION ==========")
print(f"Sales files inspected: {len(sales_files)}")
print(f"Total sales records: {len(sales)}")
print(f"Distinct issue types: {report['issue'].nunique() if not report.empty else 0}")
print(f"Total issue findings: {len(report)}")
print(f"Report: {OUT / 'sales_quality_issues.csv'}")

if not report.empty:
    print("\nIssue summary:")
    print(
        report.groupby("issue")["record_count"]
        .sum()
        .sort_values(ascending=False)
        .to_string()
    )
