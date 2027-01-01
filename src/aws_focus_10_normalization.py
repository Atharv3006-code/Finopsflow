from pathlib import Path

import pandas as pd

from focus_schema_contract import (
    COMMON_COLUMNS,
    CONFORMANCE_STATUS,
    COST_SEMANTIC_RULES,
    SCHEMA_VERSION,
)

BASE_DIR = Path(__file__).resolve().parents[1]

SOURCE_FILE = BASE_DIR / "data" / "aws" / "aws_cur_mock.csv"
OUTPUT_FILE = BASE_DIR / "data" / "processed" / "aws_focus_normalized.csv"
METADATA_FILE = BASE_DIR / "outputs" / "aws_source_metadata.csv"

EXPECTED_RECORDS = 10_000

SOURCE_COLUMNS = [
    "bill/BillingPeriodStartDate",
    "bill/BillingPeriodEndDate",
    "lineItem/UsageAccountId",
    "lineItem/LineItemType",
    "lineItem/ProductCode",
    "lineItem/UsageType",
    "lineItem/Operation",
    "lineItem/UsageAmount",
    "lineItem/UnblendedRate",
    "lineItem/UnblendedCost",
    "product/region",
    "product/servicecode",
    "lineItem/ResourceId",
]


def main():
    print("===== AWS FOCUS NORMALIZATION =====")
    print(f"Schema version: {SCHEMA_VERSION}")
    print(f"Conformance status: {CONFORMANCE_STATUS}")

    if not SOURCE_FILE.exists():
        raise FileNotFoundError(f"Canonical AWS source not found: {SOURCE_FILE}")

    source = pd.read_csv(
        SOURCE_FILE,
        dtype=str,
        keep_default_na=False,
    )

    if list(source.columns) != SOURCE_COLUMNS:
        raise ValueError("AWS source columns do not match the expected source schema.")

    if len(source) != EXPECTED_RECORDS:
        raise ValueError(
            f"Expected {EXPECTED_RECORDS:,} source records, "
            f"found {len(source):,}."
        )

    if source.empty:
        raise ValueError("AWS source dataset is empty.")

    if source.duplicated().any():
        raise ValueError("Duplicate records found in the AWS source.")

    if source.eq("").any().any():
        raise ValueError("Blank values found in the AWS source.")

    if not source["lineItem/LineItemType"].eq("Usage").all():
        raise ValueError("Unexpected AWS line item types found.")

    numeric_columns = [
        "lineItem/UsageAmount",
        "lineItem/UnblendedRate",
        "lineItem/UnblendedCost",
    ]

    for column in numeric_columns:
        converted = pd.to_numeric(source[column], errors="coerce")
        if converted.isna().any():
            raise ValueError(f"Invalid numeric values found in {column}.")

    start_column = "bill/BillingPeriodStartDate"
    end_column = "bill/BillingPeriodEndDate"

    start_dates = pd.to_datetime(source[start_column], errors="coerce")
    end_dates = pd.to_datetime(source[end_column], errors="coerce")

    if start_dates.isna().any() or end_dates.isna().any():
        raise ValueError("Invalid billing period dates found.")

    if (start_dates > end_dates).any():
        raise ValueError("Billing period start date is after end date.")

    # Preserve all original AWS source columns separately.
    metadata = source.copy()

    # Build the normalized output using the shared schema contract.
    normalized = pd.DataFrame(index=source.index)

    for column in COMMON_COLUMNS:
        normalized[column] = ""

    normalized["ProviderName"] = "AWS"
    normalized["ChargeCategory"] = "Usage"
    normalized["SubAccountId"] = source["lineItem/UsageAccountId"]
    normalized["ServiceName"] = source["product/servicecode"]
    normalized["ResourceId"] = source["lineItem/ResourceId"]
    normalized["RegionName"] = source["product/region"]
    normalized["ConsumedQuantity"] = source["lineItem/UsageAmount"]

    normalized["BillingPeriodStart"] = source[start_column]
    normalized["BillingPeriodEnd"] = source[end_column]

    aws_cost_rule = COST_SEMANTIC_RULES["AWS"]
    source_cost_field = aws_cost_rule["source_field"]

    normalized["SourceCost"] = source[source_cost_field]
    normalized["SourceCostType"] = aws_cost_rule["source_cost_type"]

    # Keep unsupported fields blank. Do not invent billing or cost values.
    normalized = normalized[COMMON_COLUMNS]

    if list(normalized.columns) != COMMON_COLUMNS:
        raise ValueError("Normalized output does not match the shared schema.")

    if len(normalized) != len(source):
        raise ValueError("Normalized record count does not match source.")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    METADATA_FILE.parent.mkdir(parents=True, exist_ok=True)

    normalized.to_csv(OUTPUT_FILE, index=False)
    metadata.to_csv(METADATA_FILE, index=False)

    print(f"Source records: {len(source):,}")
    print(f"Normalized records: {len(normalized):,}")
    print(f"Normalized columns: {len(normalized.columns)}")
    print(f"Output: {OUTPUT_FILE}")
    print(f"Source metadata: {METADATA_FILE}")
    print("Source metadata preserved: YES")
    print("Unsupported billing/cost fields fabricated: NO")
    print("Original source CSV modified: NO")
    print("DuckDB database modified: NO")
    print("===== NORMALIZATION COMPLETED =====")


if __name__ == "__main__":
    main()