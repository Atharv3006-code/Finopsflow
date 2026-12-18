
from pathlib import Path

import duckdb
import pandas as pd

# 1. Locate project folders
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = BASE_DIR / "data" / "raw" / "focus_sample_100000_data.csv"
DATABASE_DIR = BASE_DIR / "database"
DATABASE_FILE = DATABASE_DIR / "finopsflow.duckdb"
REPORT_FILE = BASE_DIR / "docs" / "azure_validation_report.md"

# 2. Check whether the approved dataset exists
if not DATA_FILE.exists():
    raise FileNotFoundError(f"Dataset not found: {DATA_FILE}")

DATABASE_DIR.mkdir(parents=True, exist_ok=True)
REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)

print("Reading approved FOCUS billing dataset...")

# Preserve important identifier columns as strings
string_columns = {
    "Id": "string",
    "BillingAccountId": "string",
    "SubAccountId": "string",
    "ResourceId": "string",
    "SkuId": "string",
    "SkuPriceId": "string",
}

df = pd.read_csv(
    DATA_FILE,
    low_memory=False,
    dtype=string_columns
)

# 3. Check required columns
required_columns = {
    "ProviderName",
    "BilledCost",
    "ServiceName",
    "BillingCurrency",
}

missing_columns = required_columns - set(df.columns)

if missing_columns:
    raise ValueError(f"Missing required columns: {sorted(missing_columns)}")

# 4. Extract Microsoft (Azure) records
azure = df[
    df["ProviderName"]
    .astype("string")
    .str.strip()
    .str.casefold()
    == "microsoft"
].copy()

if azure.empty:
    raise ValueError("No Microsoft records found in the source dataset.")

# Convert BilledCost to numeric for calculations
azure["BilledCost"] = pd.to_numeric(
    azure["BilledCost"],
    errors="coerce"
)

# 5. Connect to DuckDB and create a separate Azure table
con = duckdb.connect(str(DATABASE_FILE))

try:
    con.register("azure_df", azure)

    con.execute("""
        CREATE OR REPLACE TABLE azure_billing AS
        SELECT * FROM azure_df
    """)

    # 6. Calculate validation metrics
    row_count = len(azure)
    column_count = len(azure.columns)
    duplicate_rows = int(azure.duplicated().sum())
    null_counts = azure.isna().sum()

    total_cost = azure["BilledCost"].sum()

    duckdb_count = con.execute(
        "SELECT COUNT(*) FROM azure_billing"
    ).fetchone()[0]

    # Currency distribution
    currency_summary = (
        azure.groupby("BillingCurrency", dropna=False)
        .agg(
            record_count=("BilledCost", "size"),
            total_billed_cost=("BilledCost", "sum")
        )
        .reset_index()
    )

    # Top 10 services by cost
    service_summary = (
        azure.groupby("ServiceName", dropna=False)["BilledCost"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    # 7. Generate validation report
    lines = [
        "# Azure Billing Validation Report",
        "",
        "## Source",
        "- Dataset: `data/raw/focus_sample_100000_data.csv`",
        "- Provider filter: Microsoft (Azure)",
        "- No mock records generated.",
        "",
        "## Validation Summary",
        f"- Source rows: {len(df):,}",
        f"- Source columns: {len(df.columns):,}",
        f"- Azure rows extracted: {row_count:,}",
        f"- Azure columns: {column_count:,}",
        f"- Exact duplicate rows: {duplicate_rows:,}",
        f"- Azure BilledCost NULL values: {int(null_counts['BilledCost']):,}",
        f"- Azure total BilledCost: {total_cost:.6f}",
        f"- DuckDB Azure rows: {duckdb_count:,}",
        "",
        "## NULL Counts by Column",
        "",
        "| Column | NULL Count |",
        "|---|---:|",
    ]

    for column, count in null_counts[null_counts > 0].items():
        lines.append(f"| {column} | {int(count):,} |")

    if not (null_counts > 0).any():
        lines.append("| None | 0 |")

    lines += [
        "",
        "## Currency Distribution",
        "",
        "| Currency | Records | Total BilledCost |",
        "|---|---:|---:|",
    ]

    for _, row in currency_summary.iterrows():
        currency = (
            row["BillingCurrency"]
            if pd.notna(row["BillingCurrency"])
            else "(NULL)"
        )
        lines.append(
            f"| {currency} | {int(row['record_count']):,} "
            f"| {row['total_billed_cost']:.6f} |"
        )

    lines += [
        "",
        "## Top 10 Azure Services by BilledCost",
        "",
        "| Service | Total BilledCost |",
        "|---|---:|",
    ]

    for service, cost in service_summary.items():
        service_name = service if pd.notna(service) else "(NULL)"
        lines.append(f"| {service_name} | {cost:.6f} |")

    lines += [
        "",
        "## Notes",
        "- Azure records are stored separately in `azure_billing`.",
        "- The existing `billing_raw` table is not replaced.",
        "- Duplicate detection uses complete-row equality.",
        "- Review currency distribution before interpreting total cost.",
        "",
    ]

    REPORT_FILE.write_text("\n".join(lines), encoding="utf-8")

    print("\nAzure ingestion completed successfully!")
    print("Azure records:", row_count)
    print("Azure columns:", column_count)
    print("Duplicate rows:", duplicate_rows)
    print("Azure total BilledCost:", round(total_cost, 6))
    print("DuckDB records:", duckdb_count)
    print("Database:", DATABASE_FILE)
    print("Report:", REPORT_FILE)

finally:
    con.close()
