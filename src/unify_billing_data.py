"""Combine normalized AWS and Azure billing data with evidence-aware checks.

This integration validates the shared schema and data integrity. It does not
claim official FOCUS 1.0 conformance; see the normalization assumptions manifest.
"""
from pathlib import Path

import pandas as pd

from focus_schema_contract import (
    ALLOWED_CHARGE_CATEGORIES,
    COMMON_COLUMNS,
    COST_COLUMNS,
    EXPECTED_PROVIDER_COUNTS,
    SCHEMA_VERSION,
    STAGING_STAGING_REQUIRED_COLUMNS,
)

BASE_DIR = Path(__file__).resolve().parent.parent
AWS_FILE = BASE_DIR / "data" / "processed" / "aws_focus_normalized.csv"
AZURE_FILE = BASE_DIR / "data" / "processed" / "azure_focus_normalized.csv"
OUTPUT_DIR = BASE_DIR / "data" / "processed"
OUTPUT_FILE = OUTPUT_DIR / "unified_billing.csv"

# Schema, provider counts and validation fields are imported from the
# canonical contract shared with focus_normalization.py.



def load_data():
    for path in (AWS_FILE, AZURE_FILE):
        if not path.exists():
            raise FileNotFoundError(f"Required normalized input not found: {path}")

    print("Loading AWS normalized data...")
    aws = pd.read_csv(AWS_FILE, low_memory=False)
    print("Loading Azure normalized data...")
    azure = pd.read_csv(AZURE_FILE, low_memory=False)
    return aws, azure


def validate_schema(aws, azure):
    if list(aws.columns) != list(azure.columns):
        raise ValueError("AWS and Azure schemas do not match!")
    if list(aws.columns) != COMMON_COLUMNS:
        raise ValueError(
            "Normalized staging schema does not match the approved 18-column "
            f"contract. Expected {EXPECTED_COLUMNS}; received {list(aws.columns)}"
        )
    missing = [column for column in REQUIRED_COLUMNS if column not in aws.columns]
    if missing:
        raise ValueError(f"Required staging columns missing: {missing}")
    print(f"Common schema {SCHEMA_VERSION} ({len(COMMON_COLUMNS)} columns): PASSED")


def integrate_data(aws, azure):
    print("Integrating AWS and Azure records...")
    return pd.concat([aws, azure], ignore_index=True)


def validate_data(df, aws_count, azure_count):
    expected_count = aws_count + azure_count
    if len(df) != expected_count:
        raise ValueError(
            f"Record count validation failed: expected {expected_count}, got {len(df)}"
        )
    if df["ProviderName"].isna().any():
        raise ValueError("Missing ProviderName found!")
    if df.duplicated().any():
        raise ValueError(f"Duplicate records found: {int(df.duplicated().sum())}")

    print("\nRecord integrity")
    print("------------------------------")
    print(f"Expected records: {expected_count:,}")
    print(f"Actual records:   {len(df):,}")
    print("Duplicate rows:   0")

    print("\nProvider distribution")
    print("------------------------------")
    observed_provider_counts = {
        str(provider): int(count)
        for provider, count in df["ProviderName"].value_counts(dropna=False).items()
    }
    print(df["ProviderName"].value_counts(dropna=False).to_string())
    if observed_provider_counts != EXPECTED_PROVIDER_COUNTS:
        raise ValueError(
            "Provider row-count validation failed: "
            f"expected {EXPECTED_PROVIDER_COUNTS}, got {observed_provider_counts}"
        )
    print("Provider row-count validation: PASSED")

    print("\nChargeCategory validation")
    print("------------------------------")
    allowed_categories = ALLOWED_CHARGE_CATEGORIES
    observed_categories = set(df["ChargeCategory"].dropna().astype(str).unique())
    invalid_categories = sorted(observed_categories - allowed_categories)
    if invalid_categories:
        raise ValueError(f"Invalid FOCUS ChargeCategory values: {invalid_categories}")
    print("Allowed observed values:", sorted(observed_categories))
    aws_rows = df["ProviderName"].eq("AWS")
    azure_rows = df["ProviderName"].eq("Microsoft")
    aws_category_nulls = int(df.loc[aws_rows, "ChargeCategory"].isna().sum())
    if aws_category_nulls:
        raise ValueError(f"AWS ChargeCategory has {aws_category_nulls} null values despite verified source crosswalk.")
    if df.loc[aws_rows, "ChargeCategory"].ne("Usage").any():
        raise ValueError("AWS ChargeCategory must be Usage for this audited Usage-only sample.")
    print("AWS rows with verified ChargeCategory=Usage:", int(aws_rows.sum()))
    print("Azure rows with unavailable ChargeCategory left null:", int(df.loc[azure_rows, "ChargeCategory"].isna().sum()))
    print("Null ChargeCategory counts by provider:")
    print(df.groupby("ProviderName")["ChargeCategory"].apply(lambda values: int(values.isna().sum())).to_string())

    print("\nCost-field validation")
    print("------------------------------")
    for column in COST_COLUMNS:
        values = pd.to_numeric(df[column], errors="coerce")
        invalid = int(values.isna().sum())
        print(f"{column} null/non-numeric: {invalid:,}")
        print(f"{column} total: {values.sum():,.6f}")
        if invalid:
            raise ValueError(f"{column} contains {invalid} null/non-numeric values")

    print("\nEffectiveCost null counts by provider")
    print("------------------------------")
    print(
        df.groupby("ProviderName")["EffectiveCost"]
        .apply(lambda values: int(values.isna().sum()))
        .to_string()
    )
    print("EffectiveCost status: PROJECT_ASSUMPTION - synthetic estimate; not provider-verified FOCUS EffectiveCost")

    print("\nCurrency distribution")
    print("------------------------------")
    print(df["BillingCurrency"].value_counts(dropna=False).to_string())

    print("\nSource cost type distribution")
    print("------------------------------")
    print(df["SourceCostType"].value_counts(dropna=False).to_string())

    print("\nNOTE: Populated estimates do not establish official FOCUS 1.0 conformance.")


def main():
    aws, azure = load_data()
    validate_schema(aws, azure)
    unified = integrate_data(aws, azure)
    validate_data(unified, len(aws), len(azure))

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    unified.to_csv(OUTPUT_FILE, index=False)

    print("\nUNIFIED DATASET CREATED")
    print("------------------------------")
    print("Output:", OUTPUT_FILE)
    print("Total records:", f"{len(unified):,}")
    print("Total columns:", len(unified.columns))


if __name__ == "__main__":
    main()
