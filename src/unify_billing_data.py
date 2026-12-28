
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

AWS_FILE = BASE_DIR / "data" / "processed" / "aws_focus_normalized.csv"
AZURE_FILE = BASE_DIR / "data" / "processed" / "azure_focus_normalized.csv"

OUTPUT_DIR = BASE_DIR / "data" / "processed"
OUTPUT_FILE = OUTPUT_DIR / "unified_billing.csv"


# --------------------------------------------------
# 2. LOAD NORMALIZED DATA
# --------------------------------------------------

def load_data():

    print("Loading AWS normalized data...")
    aws = pd.read_csv(AWS_FILE)

    print("Loading Azure normalized data...")
    azure = pd.read_csv(AZURE_FILE)

    return aws, azure


# --------------------------------------------------
# 3. VALIDATE COMMON SCHEMA
# --------------------------------------------------

def validate_schema(aws, azure):

    if list(aws.columns) != list(azure.columns):
        raise ValueError("AWS and Azure schemas do not match!")

    print("Common schema validation: PASSED")


# --------------------------------------------------
# 4. UNIFY BILLING DATA
# --------------------------------------------------

def integrate_data(aws, azure):

    print("Integrating AWS and Azure records...")

    unified = pd.concat(
        [aws, azure],
        ignore_index=True
    )

    return unified


# --------------------------------------------------
# 5. VALIDATE INTEGRATED DATA
# --------------------------------------------------

def validate_data(df, aws_count, azure_count):

    expected_count = aws_count + azure_count

    if len(df) != expected_count:
        raise ValueError("Record count validation failed!")

    if df["ProviderName"].isna().any():
        raise ValueError("Missing ProviderName found!")

    if df.duplicated().any():
        raise ValueError("Duplicate records found!")

    if "EffectiveCost" not in df.columns:
        raise ValueError("EffectiveCost column is missing!")

    effective_cost_nulls = df["EffectiveCost"].isna().sum()
    if effective_cost_nulls > 0:
        raise ValueError(
            f"EffectiveCost contains {effective_cost_nulls} NULL values!"
        )

    print("\nINTEGRATION VALIDATION")
    print("------------------------------")

    print("Expected records:", expected_count)
    print("Actual records:", len(df))
    print("Record count: PASSED")
    print("Provider validation: PASSED")
    print("Duplicate validation: PASSED")
    print("EffectiveCost null validation: PASSED")

    print("\\nEffectiveCost totals by provider:")
    print(df.groupby("ProviderName")["EffectiveCost"].sum().round(2))

    print("\nProvider distribution:")
    print(df["ProviderName"].value_counts())

    print("\nSource cost type distribution:")
    print(df["SourceCostType"].value_counts())

    print("\nCurrency distribution:")
    print(df["BillingCurrency"].value_counts(dropna=False))


# --------------------------------------------------
# 6. MAIN EXECUTION
# --------------------------------------------------

def main():

    aws, azure = load_data()

    validate_schema(aws, azure)

    unified = integrate_data(aws, azure)

    validate_data(
        unified,
        len(aws),
        len(azure)
    )

    unified.to_csv(OUTPUT_FILE, index=False)

    print("\nUNIFIED DATASET CREATED")
    print("------------------------------")
    print("Output:", OUTPUT_FILE)
    print("Total records:", len(unified))
    print("Total columns:", len(unified.columns))


if __name__ == "__main__":
    main()
