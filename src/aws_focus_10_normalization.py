
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]

SOURCE_FILE = BASE_DIR / "data" / "aws" / "aws_cur_mock.csv"
OUTPUT_FILE = BASE_DIR / "outputs" / "aws_focus_integration.csv"
METADATA_FILE = BASE_DIR / "outputs" / "aws_source_metadata.csv"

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
    "BillingAccountId",
    "SubAccountId",
    "ProviderName",
    "ServiceName",
    "ResourceId",
    "RegionName",
    "ConsumedQuantity",
    "ConsumedUnit",
    "BillingCurrency",
    "BilledCost",
    "ChargePeriodStart",
    "ChargePeriodEnd",
    "EffectiveCost",
    "ServiceCategory",
    "ChargeCategory",
    "BillingAccountName",
    "SubAccountName",
    "RegionId",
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
            "Unexpected source columns or column order.\n"
            f"Expected: {SOURCE_COLUMNS}\n"
            f"Found: {list(source.columns)}"
        )

    if source.empty:
        raise ValueError("Source dataset is empty.")

    # Keep an exact column-for-column copy of the original AWS fields
    # for traceability. This does not modify the original source file.
    metadata = source.copy()

    # Build the common 18-column integration schema.
    # Unsupported fields are deliberately left empty rather than guessed.
    normalized = pd.DataFrame(index=source.index)

    for column in INTEGRATION_COLUMNS:
        normalized[column] = pd.NA

    # Supported mappings based on the finalized AWS mapping document.
    normalized["ProviderName"] = "AWS"
    normalized["ResourceId"] = source["lineItem/ResourceId"]
    normalized["RegionId"] = source["product/region"]

    # The source contains Usage for all records.
    normalized["ChargeCategory"] = source["lineItem/LineItemType"].map(
        {"Usage": "Usage"}
    )

    if normalized["ChargeCategory"].isna().any():
        raise ValueError("Unsupported LineItemType value found.")

    if list(normalized.columns) != INTEGRATION_COLUMNS:
        raise ValueError("Integration output schema does not match.")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    normalized.to_csv(OUTPUT_FILE, index=False)
    metadata.to_csv(METADATA_FILE, index=False)

    print("\n===== AWS FOCUS 1.0 INTEGRATION NORMALIZATION =====")
    print(f"Source file       : {SOURCE_FILE}")
    print(f"Source records    : {len(source):,}")
    print(f"Source columns    : {len(source.columns)}")
    print(f"Integration file  : {OUTPUT_FILE}")
    print(f"Integration rows  : {len(normalized):,}")
    print(f"Integration cols  : {len(normalized.columns)}")
    print(f"Metadata file     : {METADATA_FILE}")
    print(f"Metadata rows     : {len(metadata):,}")
    print("\nMapped fields:")
    print("- ProviderName = AWS")
    print("- ResourceId = lineItem/ResourceId")
    print("- RegionId = product/region")
    print("- ChargeCategory = Usage")
    print("\nUnsupported fields remain empty; no cost or date values were invented.")
    print("Original source CSV and DuckDB were not modified.")

if __name__ == "__main__":
    main()
