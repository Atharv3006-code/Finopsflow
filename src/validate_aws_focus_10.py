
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

OUTPUT_COLUMNS = [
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

checks = []


def add_check(description, condition):
    passed = bool(condition)
    checks.append(passed)
    print(
        f"{len(checks):02d}. {description}: "
        f"{'PASS' if passed else 'FAIL'}"
    )


def main():
    print("\n===== AWS FOCUS INTERIM INTEGRATION VALIDATION =====")

    # 1–3: File existence
    add_check("Canonical source file exists", SOURCE_FILE.is_file())
    add_check("Integration output file exists", OUTPUT_FILE.is_file())
    add_check("Source metadata file exists", METADATA_FILE.is_file())

    if not all([SOURCE_FILE.is_file(), OUTPUT_FILE.is_file(), METADATA_FILE.is_file()]):
        raise SystemExit("\nVALIDATION STOPPED: Required file missing.")

    source = pd.read_csv(SOURCE_FILE, dtype=str, keep_default_na=False)
    output = pd.read_csv(OUTPUT_FILE, dtype=str, keep_default_na=False)
    metadata = pd.read_csv(METADATA_FILE, dtype=str, keep_default_na=False)

    print(f"\nExpected source records : {EXPECTED_RECORDS:,}")
    print(f"Actual source records   : {len(source):,}")
    print(f"Actual output records   : {len(output):,}")
    print(f"Actual metadata records : {len(metadata):,}")

    # 4–8: Schema and row counts
    add_check("Canonical source contains exactly 10,000 records", len(source) == EXPECTED_RECORDS)
    add_check("Source has expected 13 columns", source.columns.tolist() == SOURCE_COLUMNS)
    add_check("Output has approved 18 columns", output.columns.tolist() == OUTPUT_COLUMNS)
    add_check("Metadata has all 13 source columns", metadata.columns.tolist() == SOURCE_COLUMNS)
    add_check("Output contains exactly 10,000 records", len(output) == EXPECTED_RECORDS)

    # 9–13: Metadata and integrity
    add_check("Metadata contains exactly 10,000 records", len(metadata) == EXPECTED_RECORDS)
    add_check("Output record count matches source", len(output) == len(source))
    add_check("Metadata record count matches source", len(metadata) == len(source))
    add_check("Metadata preserves complete original source", metadata.equals(source))
    add_check("Source has no duplicate records", not source.duplicated().any())

    # 14–17: Source validity
    numeric_columns = [
        "lineItem/UsageAmount",
        "lineItem/UnblendedRate",
        "lineItem/UnblendedCost",
    ]

    numeric_valid = all(
        pd.to_numeric(source[column], errors="coerce").notna().all()
        for column in numeric_columns
    )
    add_check("Source numeric fields contain valid values", numeric_valid)

    dates_start = pd.to_datetime(
        source["bill/BillingPeriodStartDate"], errors="coerce"
    )
    dates_end = pd.to_datetime(
        source["bill/BillingPeriodEndDate"], errors="coerce"
    )

    add_check("Billing period start dates are valid", dates_start.notna().all())
    add_check("Billing period end dates are valid", dates_end.notna().all())
    add_check(
        "Billing period start is not after end",
        (dates_start <= dates_end).all()
    )

    # 18–27: Supported mappings
    add_check("ProviderName is AWS", output["ProviderName"].eq("AWS").all())
    add_check("ChargeCategory is Usage", output["ChargeCategory"].eq("Usage").all())
    add_check(
        "SubAccountId maps to UsageAccountId",
        output["SubAccountId"].equals(source["lineItem/UsageAccountId"])
    )
    add_check(
        "ServiceName maps to product/servicecode",
        output["ServiceName"].equals(source["product/servicecode"])
    )
    add_check(
        "ResourceId maps to source ResourceId",
        output["ResourceId"].equals(source["lineItem/ResourceId"])
    )
    add_check(
        "RegionName maps to product/region",
        output["RegionName"].equals(source["product/region"])
    )

    consumed = pd.to_numeric(output["ConsumedQuantity"], errors="coerce")
    expected_consumed = pd.to_numeric(
        source["lineItem/UsageAmount"], errors="coerce"
    )
    add_check(
        "ConsumedQuantity maps to UsageAmount",
        consumed.equals(expected_consumed)
    )

    add_check(
        "BillingPeriodStart maps to source start",
        output["BillingPeriodStart"].equals(
            source["bill/BillingPeriodStartDate"]
        )
    )
    add_check(
        "BillingPeriodEnd maps to source end",
        output["BillingPeriodEnd"].equals(
            source["bill/BillingPeriodEndDate"]
        )
    )

    source_cost = pd.to_numeric(output["SourceCost"], errors="coerce")
    expected_cost = pd.to_numeric(
        source["lineItem/UnblendedCost"], errors="coerce"
    )
    add_check(
        "SourceCost preserves UnblendedCost",
        source_cost.equals(expected_cost)
    )

    # 28–29: Cost semantics and unsupported fields
    add_check(
        "SourceCostType is UnblendedCost",
        output["SourceCostType"].eq("UnblendedCost").all()
    )

    unsupported = [
        "BillingAccountId",
        "ConsumedUnit",
        "ChargePeriodStart",
        "ChargePeriodEnd",
        "BillingCurrency",
        "BilledCost",
        "EffectiveCost",
    ]

    add_check(
        "Unsupported fields remain blank without fabricated values",
        (output[unsupported] == "").all().all()
    )

    passed = sum(checks)
    failed = len(checks) - passed

    print("\n===== VALIDATION SUMMARY =====")
    print(f"Total checks   : {len(checks)}")
    print(f"Passed checks  : {passed}")
    print(f"Failed checks  : {failed}")
    print(f"Source records : {len(source):,}")
    print(f"Output records : {len(output):,}")
    print(f"Metadata rows  : {len(metadata):,}")

    if len(checks) == 29 and failed == 0:
        print("\nALL 29 VALIDATION CHECKS PASSED.")
    else:
        print("\nVALIDATION FAILED.")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
