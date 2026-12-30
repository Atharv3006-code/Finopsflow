
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent

SOURCE_FILE = BASE_DIR / "data" / "aws" / "aws_cur_mock_10000_backup.csv"
OUTPUT_FILE = BASE_DIR / "outputs" / "aws_focus_10k_candidate.csv"

REQUIRED_COLUMNS = [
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

NUMERIC_COLUMNS = [
    "lineItem/UsageAmount",
    "lineItem/UnblendedRate",
    "lineItem/UnblendedCost",
]


def main():
    if not SOURCE_FILE.is_file():
        raise FileNotFoundError(f"Source dataset not found: {SOURCE_FILE}")

    # Read the original source. Never write to this file.
    source = pd.read_csv(
        SOURCE_FILE,
        dtype={
            "lineItem/UsageAccountId": "string",
            "lineItem/ResourceId": "string",
        },
    )

    missing_columns = set(REQUIRED_COLUMNS) - set(source.columns)
    if missing_columns:
        raise ValueError(f"Missing source columns: {sorted(missing_columns)}")

    if source.empty:
        raise ValueError("Source dataset is empty.")

    if source[REQUIRED_COLUMNS].isna().any().any():
        raise ValueError("Source contains NULL values in required columns.")

    # Parse dates strictly.
    start = pd.to_datetime(
        source["bill/BillingPeriodStartDate"], errors="raise"
    )
    end = pd.to_datetime(
        source["bill/BillingPeriodEndDate"], errors="raise"
    )

    if not (start < end).all():
        raise ValueError("Invalid billing period: every start must precede its end.")

    # Validate source numeric fields before copying them.
    numeric_values = {}
    for column in NUMERIC_COLUMNS:
        numeric_values[column] = pd.to_numeric(
            source[column], errors="raise"
        )
        if numeric_values[column].isna().any():
            raise ValueError(f"NULL numeric values found in {column}.")

    charge_category = source["lineItem/LineItemType"].map({
        "Usage": "Usage"
    })

    if charge_category.isna().any():
        raise ValueError("Unsupported LineItemType value found.")

    normalized = pd.DataFrame({
        "BillingPeriodStart": start,
        "BillingPeriodEnd": end,
        "ChargeCategory": charge_category,
        "RegionId": source["product/region"].astype("string"),
        "ResourceId": source["lineItem/ResourceId"].astype("string"),
        "AwsUsageAccountId": source["lineItem/UsageAccountId"].astype("string"),
        "AwsProductCode": source["lineItem/ProductCode"].astype("string"),
        "AwsServiceCode": source["product/servicecode"].astype("string"),
        "AwsUsageType": source["lineItem/UsageType"].astype("string"),
        "AwsOperation": source["lineItem/Operation"].astype("string"),
        "AwsUsageAmount": numeric_values["lineItem/UsageAmount"],
        "AwsUnblendedRate": numeric_values["lineItem/UnblendedRate"],
        "AwsUnblendedCost": numeric_values["lineItem/UnblendedCost"],
        "AwsLineItemType": source["lineItem/LineItemType"].astype("string"),
    })

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    normalized.to_csv(OUTPUT_FILE, index=False)

    print("\n===== AWS FOCUS 1.0 CANDIDATE NORMALIZATION =====")
    print(f"Source file       : {SOURCE_FILE}")
    print(f"Source records    : {len(source)}")
    print(f"Output records    : {len(normalized)}")
    print(f"Source columns    : {len(source.columns)}")
    print(f"Output columns    : {len(normalized.columns)}")
    print(f"Output file       : {OUTPUT_FILE}")

    print("\n===== DATA TYPE CHECKS =====")
    print("Billing dates parsed successfully: PASS")
    print("Usage amount is numeric:", pd.api.types.is_numeric_dtype(normalized["AwsUsageAmount"]))
    print("Unblended rate is numeric:", pd.api.types.is_numeric_dtype(normalized["AwsUnblendedRate"]))
    print("Unblended cost is numeric:", pd.api.types.is_numeric_dtype(normalized["AwsUnblendedCost"]))
    print("Account and resource IDs preserved as strings: PASS")

    print("\n===== BILLING PERIOD CHECKS =====")
    print("All billing periods have start before end: PASS")
    print(f"Billing period start: {start.min()}")
    print(f"Billing period end  : {end.max()}")

    print("\n===== COST HANDLING =====")
    print("BilledCost: NOT MAPPED")
    print("EffectiveCost: NOT MAPPED")
    print("AwsUnblendedCost: Preserved as AWS source metadata")
    print("No FOCUS cost values were fabricated.")

    print("\nPartial FOCUS 1.0 candidate generated.")
    print("This is NOT a fully FOCUS 1.0 compliant dataset.")


if __name__ == "__main__":
    main()
