
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]

SOURCE_FILE = BASE_DIR / "data" / "aws" / "aws_cur_mock.csv"
OUTPUT_FILE = BASE_DIR / "outputs" / "aws_focus_integration.csv"
METADATA_FILE = BASE_DIR / "outputs" / "aws_source_metadata.csv"

EXPECTED_SOURCE_COLUMNS = [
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

EXPECTED_OUTPUT_COLUMNS = [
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

UNSUPPORTED_COLUMNS = [
    "BillingAccountId",
    "SubAccountId",
    "ServiceName",
    "RegionName",
    "ConsumedQuantity",
    "ConsumedUnit",
    "BillingCurrency",
    "BilledCost",
    "ChargePeriodStart",
    "ChargePeriodEnd",
    "EffectiveCost",
    "ServiceCategory",
    "BillingAccountName",
    "SubAccountName",
]


def main():
    for path in [SOURCE_FILE, OUTPUT_FILE, METADATA_FILE]:
        if not path.is_file():
            raise FileNotFoundError(f"Required file missing: {path}")

    source = pd.read_csv(SOURCE_FILE, dtype=str, keep_default_na=False)
    output = pd.read_csv(OUTPUT_FILE, dtype=str, keep_default_na=False)
    metadata = pd.read_csv(METADATA_FILE, dtype=str, keep_default_na=False)

    checks = []

    def add_check(description, passed):
        checks.append((description, bool(passed)))

    # 1–12: File, schema, row-count and source-preservation checks
    add_check("Canonical source file exists", SOURCE_FILE.is_file())
    add_check("Integration output file exists", OUTPUT_FILE.is_file())
    add_check("AWS metadata file exists", METADATA_FILE.is_file())
    add_check("Source has exactly 13 expected columns",
              list(source.columns) == EXPECTED_SOURCE_COLUMNS)
    add_check("Canonical source has 1,000,000 records",
              len(source) == 1_000_000)
    add_check("Source contains no missing or empty values",
              not source.eq("").any().any())
    add_check("Source contains no exact duplicate records",
              not source.duplicated().any())
    add_check("Integration output has exactly 18 expected columns",
              list(output.columns) == EXPECTED_OUTPUT_COLUMNS)
    add_check("Integration output row count matches source",
              len(output) == len(source))
    add_check("Metadata contains all 13 original source columns",
              list(metadata.columns) == EXPECTED_SOURCE_COLUMNS)
    add_check("Metadata row count matches source",
              len(metadata) == len(source))
    add_check("Metadata preserves the complete source dataset",
              metadata.equals(source))

    # 13–17: Supported field mapping checks
    add_check("ProviderName is AWS for every record",
              output["ProviderName"].eq("AWS").all())
    add_check("ResourceId is preserved",
              output["ResourceId"].equals(source["lineItem/ResourceId"]))
    add_check("RegionId is preserved",
              output["RegionId"].equals(source["product/region"]))
    add_check("ChargeCategory is Usage for every record",
              output["ChargeCategory"].eq("Usage").all())
    add_check("ChargeCategory contains only supported Usage values",
              set(output["ChargeCategory"].unique()) == {"Usage"})

    # 18–29: Unsupported fields must remain empty.
    # Grouped checks keep the total at exactly 29.
    add_check("BillingAccountId remains empty",
              output["BillingAccountId"].eq("").all())
    add_check("SubAccountId remains empty",
              output["SubAccountId"].eq("").all())
    add_check("ServiceName remains empty",
              output["ServiceName"].eq("").all())
    add_check("RegionName remains empty",
              output["RegionName"].eq("").all())
    add_check("ConsumedQuantity remains empty",
              output["ConsumedQuantity"].eq("").all())
    add_check("ConsumedUnit remains empty",
              output["ConsumedUnit"].eq("").all())
    add_check("BillingCurrency remains empty",
              output["BillingCurrency"].eq("").all())
    add_check("BilledCost remains empty",
              output["BilledCost"].eq("").all())
    add_check("ChargePeriodStart and ChargePeriodEnd remain empty",
              output["ChargePeriodStart"].eq("").all()
              and output["ChargePeriodEnd"].eq("").all())
    add_check("EffectiveCost remains empty",
              output["EffectiveCost"].eq("").all())
    add_check("ServiceCategory remains empty",
              output["ServiceCategory"].eq("").all())
    add_check("BillingAccountName, SubAccountName remain empty",
              output["BillingAccountName"].eq("").all()
              and output["SubAccountName"].eq("").all())

    passed = sum(result for _, result in checks)
    total = len(checks)

    print("\n===== AWS FOCUS 1.0 INTEGRATION VALIDATION =====")

    for number, (description, result) in enumerate(checks, start=1):
        status = "PASS" if result else "FAIL"
        print(f"{number:02d}. {description}: {status}")

    print("\n===== VALIDATION SUMMARY =====")
    print(f"Checks passed : {passed}/{total}")
    print(f"Checks failed : {total - passed}/{total}")
    print(f"Source records: {len(source):,}")
    print(f"Output records: {len(output):,}")
    print(f"Output columns: {len(output.columns)}")

    if passed != total:
        raise SystemExit("VALIDATION FAILED. Review the failed checks.")

    print("\nALL 29 VALIDATION CHECKS PASSED.")


if __name__ == "__main__":
    main()
