
import pandas as pd
from pathlib import Path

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
    "BillingAccountId", "SubAccountId", "ProviderName",
    "ServiceName", "ResourceId", "RegionName",
    "ConsumedQuantity", "ConsumedUnit", "BillingCurrency",
    "BilledCost", "ChargePeriodStart", "ChargePeriodEnd",
    "EffectiveCost", "ServiceCategory", "ChargeCategory",
    "BillingAccountName", "SubAccountName", "RegionId"
]

checks = []


def add_check(description, condition):
    checks.append((description, bool(condition)))


def all_empty(df, columns):
    return all((df[column] == "").all() for column in columns)


print("\n===== AWS FOCUS 1.0 INTEGRATION VALIDATION =====")

# 1-3: File existence
add_check("Canonical source file exists", SOURCE_FILE.is_file())
add_check("Integration output file exists", OUTPUT_FILE.is_file())
add_check("AWS metadata file exists", METADATA_FILE.is_file())

if not all(path.is_file() for path in [
    SOURCE_FILE, OUTPUT_FILE, METADATA_FILE
]):
    for i, (description, passed) in enumerate(checks, 1):
        print(f"{i:02}. {description}: {'PASS' if passed else 'FAIL'}")
    raise SystemExit("Required file missing. Validation stopped.")

# Load all values as strings to preserve source data.
source = pd.read_csv(SOURCE_FILE, dtype=str, keep_default_na=False)
output = pd.read_csv(OUTPUT_FILE, dtype=str, keep_default_na=False)
metadata = pd.read_csv(METADATA_FILE, dtype=str, keep_default_na=False)

expected_source_records = len(source)

# 4-12: Structure and record integrity
add_check("Source contains records", expected_source_records > 0)

add_check(
    "Source has exactly 13 expected columns",
    source.columns.tolist() == EXPECTED_SOURCE_COLUMNS
)

add_check(
    "Output has exactly 18 expected columns",
    output.columns.tolist() == EXPECTED_OUTPUT_COLUMNS
)

add_check(
    "Metadata preserves the 13 source columns",
    metadata.columns.tolist() == EXPECTED_SOURCE_COLUMNS
)

add_check(
    "Output record count matches selected source",
    len(output) == expected_source_records
)

add_check(
    "Metadata record count matches selected source",
    len(metadata) == expected_source_records
)

add_check(
    "Metadata exactly preserves the original source",
    metadata.equals(source)
)

add_check(
    "Source contains no exact duplicate records",
    source.duplicated().sum() == 0
)

add_check(
    "Source contains no empty values",
    not (source == "").any().any()
)

# 13-15: Data types
add_check(
    "Source columns are loaded as strings",
    all(dtype == object for dtype in source.dtypes)
)

add_check(
    "Output columns are loaded as strings",
    all(dtype == object for dtype in output.dtypes)
)

add_check(
    "Metadata columns are loaded as strings",
    all(dtype == object for dtype in metadata.dtypes)
)

# 16-18: Date validation
start_dates = pd.to_datetime(
    source["bill/BillingPeriodStartDate"], errors="coerce"
)

end_dates = pd.to_datetime(
    source["bill/BillingPeriodEndDate"], errors="coerce"
)

add_check(
    "Billing period start dates are valid",
    start_dates.notna().all()
)

add_check(
    "Billing period end dates are valid",
    end_dates.notna().all()
)

add_check(
    "Billing period start dates precede end dates",
    (start_dates < end_dates).all()
)

# 19-22: Numeric validation and preservation
numeric_columns = [
    "lineItem/UsageAmount",
    "lineItem/UnblendedRate",
    "lineItem/UnblendedCost",
]

numeric_values = {
    column: pd.to_numeric(source[column], errors="coerce")
    for column in numeric_columns
}

for column, label in [
    ("lineItem/UsageAmount", "UsageAmount"),
    ("lineItem/UnblendedRate", "UnblendedRate"),
    ("lineItem/UnblendedCost", "UnblendedCost"),
]:
    add_check(
        f"{label} contains valid numeric values",
        numeric_values[column].notna().all()
    )

add_check(
    "Numeric source values are preserved in metadata",
    all(
        source[column].equals(metadata[column])
        for column in numeric_columns
    )
)

# 23-26: Supported mappings
add_check(
    "ProviderName is AWS for every record",
    (output["ProviderName"] == "AWS").all()
)

add_check(
    "ResourceId is preserved",
    output["ResourceId"].equals(source["lineItem/ResourceId"])
)

add_check(
    "RegionId is preserved",
    output["RegionId"].equals(source["product/region"])
)

add_check(
    "ChargeCategory is Usage for every record",
    (output["ChargeCategory"] == "Usage").all()
)

# 27-28: Preserve both AWS service identifiers in metadata
add_check(
    "AWS ProductCode is preserved in metadata",
    metadata["lineItem/ProductCode"].equals(
        source["lineItem/ProductCode"]
    )
)

add_check(
    "AWS servicecode is preserved in metadata",
    metadata["product/servicecode"].equals(
        source["product/servicecode"]
    )
)

# 29: Unsupported FOCUS fields must remain empty
unsupported_columns = [
    "BillingAccountId", "SubAccountId",
    "BillingAccountName", "SubAccountName",
    "ServiceName", "ServiceCategory",
    "RegionName", "ConsumedQuantity",
    "ConsumedUnit", "BillingCurrency",
    "BilledCost", "EffectiveCost",
    "ChargePeriodStart", "ChargePeriodEnd",
]

add_check(
    "All unsupported FOCUS fields remain empty",
    all_empty(output, unsupported_columns)
)

# Display results
for i, (description, passed) in enumerate(checks, 1):
    print(f"{i:02}. {description}: {'PASS' if passed else 'FAIL'}")

passed_count = sum(passed for _, passed in checks)
failed_count = len(checks) - passed_count

print("\n===== VALIDATION SUMMARY =====")
print(f"Checks passed : {passed_count}/{len(checks)}")
print(f"Checks failed : {failed_count}/{len(checks)}")
print(f"Source records: {len(source):,}")
print(f"Output records: {len(output):,}")
print(f"Output columns: {len(output.columns)}")

if failed_count == 0 and len(checks) == 29:
    print("\nALL 29 VALIDATION CHECKS PASSED.")
else:
    print("\nVALIDATION FAILED. Review the failed checks.")
    raise SystemExit(1)
