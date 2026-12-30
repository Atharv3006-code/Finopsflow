
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent

SOURCE_FILE = BASE_DIR / "data" / "aws" / "aws_cur_mock_10000_backup.csv"
OUTPUT_FILE = BASE_DIR / "outputs" / "aws_focus_10k_candidate.csv"


def main():
    if not SOURCE_FILE.is_file():
        raise FileNotFoundError(f"Source file missing: {SOURCE_FILE}")

    if not OUTPUT_FILE.is_file():
        raise FileNotFoundError(f"Output file missing: {OUTPUT_FILE}")

    source = pd.read_csv(
        SOURCE_FILE,
        dtype={
            "lineItem/UsageAccountId": "string",
            "lineItem/LineItemType": "string",
            "lineItem/ProductCode": "string",
            "lineItem/UsageType": "string",
            "lineItem/Operation": "string",
            "product/region": "string",
            "product/servicecode": "string",
            "lineItem/ResourceId": "string",
        },
    )

    output = pd.read_csv(
        OUTPUT_FILE,
        dtype={
            "ChargeCategory": "string",
            "RegionId": "string",
            "ResourceId": "string",
            "AwsUsageAccountId": "string",
            "AwsProductCode": "string",
            "AwsServiceCode": "string",
            "AwsUsageType": "string",
            "AwsOperation": "string",
            "AwsLineItemType": "string",
        },
    )

    results = {}

    # String data-type checks
    source_text_columns = [
        "lineItem/UsageAccountId",
        "lineItem/LineItemType",
        "lineItem/ProductCode",
        "lineItem/UsageType",
        "lineItem/Operation",
        "product/region",
        "product/servicecode",
        "lineItem/ResourceId",
    ]

    output_text_columns = [
        "ChargeCategory",
        "RegionId",
        "ResourceId",
        "AwsUsageAccountId",
        "AwsProductCode",
        "AwsServiceCode",
        "AwsUsageType",
        "AwsOperation",
        "AwsLineItemType",
    ]

    results["Source text fields have string data types"] = all(
        pd.api.types.is_string_dtype(source[col].dtype)
        for col in source_text_columns
    )

    results["Output text fields have string data types"] = all(
        pd.api.types.is_string_dtype(output[col].dtype)
        for col in output_text_columns
    )

    # Record and schema checks
    results["Source has 13 expected columns"] = len(source.columns) == 13
    results["Source and output record counts match"] = (
        len(source) == len(output) == 10000
    )

    mapped = [
        "BillingPeriodStart",
        "BillingPeriodEnd",
        "ChargeCategory",
        "RegionId",
        "ResourceId",
    ]

    results["All mapped fields exist"] = set(mapped).issubset(output.columns)
    results["Mapped fields contain no NULL values"] = (
        output[mapped].notna().all().all()
    )

    # Date and billing-period checks
    source_start = pd.to_datetime(
        source["bill/BillingPeriodStartDate"], errors="coerce"
    )
    source_end = pd.to_datetime(
        source["bill/BillingPeriodEndDate"], errors="coerce"
    )
    output_start = pd.to_datetime(
        output["BillingPeriodStart"], errors="coerce"
    )
    output_end = pd.to_datetime(
        output["BillingPeriodEnd"], errors="coerce"
    )

    results["Source billing dates are valid"] = (
        source_start.notna().all() and source_end.notna().all()
    )

    results["Output billing dates are valid"] = (
        output_start.notna().all() and output_end.notna().all()
    )

    results["Source billing periods have start before end"] = (
        (source_start < source_end).all()
    )

    results["Output billing periods have start before end"] = (
        (output_start < output_end).all()
    )

    results["Billing period start preserved"] = output_start.equals(
        source_start
    )

    results["Billing period end preserved"] = output_end.equals(
        source_end
    )

    # Numeric data-type and value checks
    numeric_source = [
        "lineItem/UsageAmount",
        "lineItem/UnblendedRate",
        "lineItem/UnblendedCost",
    ]

    numeric_output = [
        "AwsUsageAmount",
        "AwsUnblendedRate",
        "AwsUnblendedCost",
    ]

    for column in numeric_source:
        converted = pd.to_numeric(source[column], errors="coerce")
        results[f"Source {column} is numeric and non-null"] = (
            converted.notna().all()
        )

    for column in numeric_output:
        converted = pd.to_numeric(output[column], errors="coerce")
        results[f"Output {column} is numeric and non-null"] = (
            converted.notna().all()
        )

    # Source preservation checks
    results["Resource IDs preserved"] = output["ResourceId"].equals(
        source["lineItem/ResourceId"]
    )

    results["AWS account IDs preserved"] = (
        output["AwsUsageAccountId"].equals(
            source["lineItem/UsageAccountId"]
        )
    )

    results["Region IDs preserved"] = output["RegionId"].equals(
        source["product/region"]
    )

    for source_column, output_column in zip(
        numeric_source, numeric_output
    ):
        results[f"{output_column} values preserved"] = (
            pd.to_numeric(
                output[output_column], errors="coerce"
            ).equals(
                pd.to_numeric(
                    source[source_column], errors="coerce"
                )
            )
        )

    # Mapping checks
    results["ChargeCategory correctly mapped"] = (
        output["ChargeCategory"].eq("Usage").all()
        and source["lineItem/LineItemType"].eq("Usage").all()
    )

    # Duplicate checks
    results["No exact duplicate source records"] = (
        source.duplicated().sum() == 0
    )

    results["No exact duplicate output records"] = (
        output.duplicated().sum() == 0
    )

    # Cost fields remain unresolved
    results["BilledCost not fabricated"] = (
        "BilledCost" not in output.columns
    )

    results["EffectiveCost not fabricated"] = (
        "EffectiveCost" not in output.columns
    )

    print("\n===== AWS FOCUS 1.0 VALIDATION REPORT =====")

    for check, passed in results.items():
        print(f"{check}: {'PASS' if passed else 'FAIL'}")

    print("\n===== DATASET SUMMARY =====")
    print(f"Source records: {len(source)}")
    print(f"Output records: {len(output)}")
    print(f"Source columns: {len(source.columns)}")
    print(f"Output columns: {len(output.columns)}")
    print(f"Unique ResourceIds: {output['ResourceId'].nunique()}")
    print(f"Source duplicate rows: {source.duplicated().sum()}")
    print(f"Output duplicate rows: {output.duplicated().sum()}")

    passed_count = sum(results.values())
    total_count = len(results)

    print("\n===== FINAL RESULT =====")
    print(f"Passed: {passed_count}/{total_count}")
    print(f"Failed: {total_count - passed_count}/{total_count}")

    if not all(results.values()):
        raise AssertionError("One or more validation checks failed.")

    print("All implemented validation checks passed.")
    print("BilledCost and EffectiveCost remain unresolved.")
    print(
        "This is a partial candidate, "
        "not a fully FOCUS 1.0 compliant dataset."
    )


if __name__ == "__main__":
    main()
