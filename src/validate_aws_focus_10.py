
from pathlib import Path

import pandas as pd

from focus_schema_contract import COMMON_COLUMNS, SCHEMA_VERSION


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

checks = []


def record_check(description, condition):
    passed = bool(condition)
    checks.append((description, passed))

    status = "PASS" if passed else "FAIL"
    print(f"{len(checks):02d}. {description}: {status}")


def main():
    global checks
    checks = []

    print("===== AWS FOCUS INTEGRATION VALIDATION =====")
    print(f"Schema version: {SCHEMA_VERSION}")

    # Check 1-3: Required files
    record_check("Canonical source file exists", SOURCE_FILE.exists())
    record_check("Integration output file exists", OUTPUT_FILE.exists())
    record_check("Source metadata file exists", METADATA_FILE.exists())

    if not all(SOURCE_FILE.exists() and OUTPUT_FILE.exists() and METADATA_FILE.exists()
               for _ in [0]):
        print("\nValidation stopped: one or more required files are missing.")
        return

    source = pd.read_csv(
        SOURCE_FILE, dtype=str, keep_default_na=False
    )
    output = pd.read_csv(
        OUTPUT_FILE, dtype=str, keep_default_na=False
    )
    metadata = pd.read_csv(
        METADATA_FILE, dtype=str, keep_default_na=False
    )

    # Check 4-7: Dataset schemas and counts
    record_check(
        "Canonical source has exactly 10,000 records",
        len(source) == EXPECTED_RECORDS,
    )

    record_check(
        "Source has expected 13 columns",
        list(source.columns) == SOURCE_COLUMNS,
    )

    record_check(
        "Output has shared 18-column schema",
        list(output.columns) == COMMON_COLUMNS,
    )

    record_check(
        "Metadata has original 13 source columns",
        list(metadata.columns) == SOURCE_COLUMNS,
    )

    # Check 8-12: Record counts and metadata preservation
    record_check(
        "Output contains exactly 10,000 records",
        len(output) == EXPECTED_RECORDS,
    )

    record_check(
        "Metadata contains exactly 10,000 records",
        len(metadata) == EXPECTED_RECORDS,
    )

    record_check(
        "Output record count matches source",
        len(output) == len(source),
    )

    record_check(
        "Metadata record count matches source",
        len(metadata) == len(source),
    )

    record_check(
        "Metadata completely preserves original source",
        metadata.equals(source),
    )

    # Check 13: Duplicate records
    record_check(
        "Source has no duplicate records",
        not source.duplicated().any(),
    )

    # Check 14: Numeric source fields
    numeric_columns = [
        "lineItem/UsageAmount",
        "lineItem/UnblendedRate",
        "lineItem/UnblendedCost",
    ]

    numeric_valid = all(
        pd.to_numeric(source[column], errors="coerce").notna().all()
        for column in numeric_columns
    )

    record_check(
        "Source numeric fields contain valid values",
        numeric_valid,
    )

    # Check 15-17: Billing dates
    start_dates = pd.to_datetime(
        source["bill/BillingPeriodStartDate"], errors="coerce"
    )
    end_dates = pd.to_datetime(
        source["bill/BillingPeriodEndDate"], errors="coerce"
    )

    record_check(
        "Billing period start dates are valid",
        start_dates.notna().all(),
    )

    record_check(
        "Billing period end dates are valid",
        end_dates.notna().all(),
    )

    record_check(
        "Billing period start dates do not exceed end dates",
        (start_dates <= end_dates).all(),
    )

    # Check 18-19: Provider and charge category
    record_check(
        "ProviderName is AWS for all records",
        output["ProviderName"].eq("AWS").all(),
    )

    record_check(
        "ChargeCategory is Usage for all records",
        output["ChargeCategory"].eq("Usage").all(),
    )

    # Check 20-27: Source-to-output mappings
    mappings = [
        (
            "SubAccountId maps to UsageAccountId",
            "SubAccountId",
            "lineItem/UsageAccountId",
        ),
        (
            "ServiceName maps to product service code",
            "ServiceName",
            "product/servicecode",
        ),
        (
            "ResourceId maps to source ResourceId",
            "ResourceId",
            "lineItem/ResourceId",
        ),
        (
            "RegionName maps to product region",
            "RegionName",
            "product/region",
        ),
        (
            "ConsumedQuantity maps to UsageAmount",
            "ConsumedQuantity",
            "lineItem/UsageAmount",
        ),
        (
            "BillingPeriodStart maps to source start date",
            "BillingPeriodStart",
            "bill/BillingPeriodStartDate",
        ),
        (
            "BillingPeriodEnd maps to source end date",
            "BillingPeriodEnd",
            "bill/BillingPeriodEndDate",
        ),
        (
            "SourceCost maps to UnblendedCost",
            "SourceCost",
            "lineItem/UnblendedCost",
        ),
    ]

    for description, output_column, source_column in mappings:
        record_check(
            description,
            output[output_column].equals(source[source_column]),
        )

    # Check 28: Cost type
    record_check(
        "SourceCostType is UnblendedCost",
        output["SourceCostType"].eq("UnblendedCost").all(),
    )

    # Check 29: Unsupported fields remain blank
    unsupported_fields = [
        "BillingAccountId",
        "ConsumedUnit",
        "ChargePeriodStart",
        "ChargePeriodEnd",
        "BillingCurrency",
        "BilledCost",
        "EffectiveCost",
    ]

    unsupported_valid = all(
        output[column].eq("").all()
        for column in unsupported_fields
    )

    record_check(
        "Unsupported fields remain empty without fabricated values",
        unsupported_valid,
    )

    # Final result
    passed_count = sum(passed for _, passed in checks)
    failed_count = len(checks) - passed_count

    print("\n===== VALIDATION SUMMARY =====")
    print(f"Total checks : {len(checks)}")
    print(f"Passed       : {passed_count}")
    print(f"Failed       : {failed_count}")

    if failed_count == 0 and len(checks) == 29:
        print("\nALL 29 VALIDATION CHECKS PASSED")
    else:
        print("\nVALIDATION FAILED")
        for description, passed in checks:
            if not passed:
                print(f"FAILED: {description}")


if __name__ == "__main__":
    main()
