

from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]

SOURCE_FILE = BASE_DIR / "data" / "aws" / "aws_cur_mock.csv"
OUTPUT_FILE = BASE_DIR / "outputs" / "aws_focus_integration.csv"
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

INTEGRATION_COLUMNS = [
    "ProviderName",
    "ChargeCategory",
    "BillingAccountId",
    "SubAccountId",
    "ServiceName",
    "ResourceId",
    "RegionName",
    "ConsumedQuantity",
    "ConsumedUnit",
    "BillingPeriodStart",
    "BillingPeriodEnd",
    "ChargePeriodStart",
    "ChargePeriodEnd",
    "BillingCurrency",
    "BilledCost",
    "EffectiveCost",
    "SourceCost",
    "SourceCostType",
]


def main():
    if not SOURCE_FILE.is_file():
        raise FileNotFoundError(f"Canonical source not found: {SOURCE_FILE}")

    source = pd.read_csv(
        SOURCE_FILE,
        dtype=str,
        keep_default_na=False,
    )

    if list(source.columns) != SOURCE_COLUMNS:
        raise ValueError(
            "Unexpected AWS source columns or column order.\n"
            f"Expected: {SOURCE_COLUMNS}\n"
            f"Found: {list(source.columns)}"
        )

    if len(source) != EXPECTED_RECORDS:
        raise ValueError(
            f"Expected {EXPECTED_RECORDS:,} source records, "
            f"but found {len(source):,}."
        )

    if source.empty:
        raise ValueError("Source dataset is empty.")

    if source.duplicated().any():
        raise ValueError("Source contains duplicate records.")

    if (source == "").any().any():
        raise ValueError("Source contains empty values.")

    line_item_types = set(source["lineItem/LineItemType"].unique())
    if line_item_types != {"Usage"}:
        raise ValueError(
            f"Unsupported line item types found: {line_item_types}"
        )

    numeric_source_columns = [
        "lineItem/UsageAmount",
        "lineItem/UnblendedRate",
        "lineItem/UnblendedCost",
    ]

    numeric_values = {}
    for column in numeric_source_columns:
        values = pd.to_numeric(source[column], errors="coerce")
        if values.isna().any():
            raise ValueError(f"Invalid numeric values in {column}.")
        numeric_values[column] = values

    start_dates = pd.to_datetime(
        source["bill/BillingPeriodStartDate"], errors="coerce"
    )
    end_dates = pd.to_datetime(
        source["bill/BillingPeriodEndDate"], errors="coerce"
    )

    if start_dates.isna().any() or end_dates.isna().any():
        raise ValueError("Invalid billing-period date values found.")

    if not (start_dates <= end_dates).all():
        raise ValueError("A billing-period start date is after its end date.")

    # Preserve every original AWS source field without modification.
    metadata = source.copy()

    # Create the approved interim 18-column integration schema.
    normalized = pd.DataFrame(index=source.index)

    for column in INTEGRATION_COLUMNS:
        normalized[column] = ""

    # Supported mappings.
    normalized["ProviderName"] = "AWS"
    normalized["ChargeCategory"] = "Usage"
    normalized["SubAccountId"] = source["lineItem/UsageAccountId"]

    # product/servicecode is selected as the common ServiceName mapping.
    # lineItem/ProductCode remains available in the source metadata.
    normalized["ServiceName"] = source["product/servicecode"]

    normalized["ResourceId"] = source["lineItem/ResourceId"]
    normalized["RegionName"] = source["product/region"]
    normalized["ConsumedQuantity"] = numeric_values[
        "lineItem/UsageAmount"
    ]

    # Preserve the supplied billing-period values.
    normalized["BillingPeriodStart"] = source[
        "bill/BillingPeriodStartDate"
    ]
    normalized["BillingPeriodEnd"] = source[
        "bill/BillingPeriodEndDate"
    ]

    # Preserve the AWS cost under its original semantic meaning.
    normalized["SourceCost"] = numeric_values[
        "lineItem/UnblendedCost"
    ]
    normalized["SourceCostType"] = "UnblendedCost"

    # Deliberately blank: unsupported or unverified fields.
    # BillingAccountId, ConsumedUnit, ChargePeriodStart,
    # ChargePeriodEnd, BillingCurrency, BilledCost and EffectiveCost.

    if list(normalized.columns) != INTEGRATION_COLUMNS:
        raise ValueError("Integration output schema does not match contract.")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    normalized.to_csv(OUTPUT_FILE, index=False)
    metadata.to_csv(METADATA_FILE, index=False)

    print("\n===== AWS FOCUS INTERIM NORMALIZATION =====")
    print(f"Canonical source : {SOURCE_FILE}")
    print(f"Source records   : {len(source):,}")
    print(f"Source columns   : {len(source.columns)}")
    print(f"Integration file : {OUTPUT_FILE}")
    print(f"Output records   : {len(normalized):,}")
    print(f"Output columns   : {len(normalized.columns)}")
    print(f"Metadata file    : {METADATA_FILE}")
    print(f"Metadata records : {len(metadata):,}")

    print("\nConfirmed mappings:")
    print("- ProviderName = AWS")
    print("- ChargeCategory = Usage")
    print("- SubAccountId = lineItem/UsageAccountId")
    print("- ServiceName = product/servicecode")
    print("- ResourceId = lineItem/ResourceId")
    print("- RegionName = product/region")
    print("- ConsumedQuantity = lineItem/UsageAmount")
    print("- BillingPeriodStart/End = AWS billing period dates")
    print("- SourceCost = lineItem/UnblendedCost")
    print("- SourceCostType = UnblendedCost")
    print("- lineItem/ProductCode retained in source metadata")

    print("\nUnsupported fields remain blank.")
    print("BilledCost and EffectiveCost are not fabricated.")
    print("Original source CSV and DuckDB were not modified.")


if __name__ == "__main__":
    main()
