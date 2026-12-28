
from pathlib import Path
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent

SOURCE_FILE = BASE_DIR / "data" / "aws" / "aws_cur_mock_10000_backup.csv"
OUTPUT_FILE = BASE_DIR / "outputs" / "aws_focus_10k_candidate.csv"


def main():
    source = pd.read_csv(SOURCE_FILE)
    output = pd.read_csv(OUTPUT_FILE)

    results = {}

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

    results["Mapped fields contain no NULL values"] = (
        output[mapped].notna().all().all()
    )

    results["Billing period start preserved"] = (
        pd.to_datetime(output["BillingPeriodStart"]).equals(
            pd.to_datetime(source["bill/BillingPeriodStartDate"])
        )
    )

    results["Billing period end preserved"] = (
        pd.to_datetime(output["BillingPeriodEnd"]).equals(
            pd.to_datetime(source["bill/BillingPeriodEndDate"])
        )
    )

    results["Resource IDs preserved"] = (
        output["ResourceId"].equals(source["lineItem/ResourceId"])
    )

    results["AWS costs preserved"] = (
        output["AwsUnblendedCost"].equals(
            source["lineItem/UnblendedCost"]
        )
    )

    results["AWS accounts preserved"] = (
        output["AwsUsageAccountId"].astype(str).equals(
            source["lineItem/UsageAccountId"].astype(str)
        )
    )

    results["ChargeCategory correctly mapped"] = (
        output["ChargeCategory"].eq("Usage").all()
        and source["lineItem/LineItemType"].eq("Usage").all()
    )

    results["Region IDs preserved"] = (
        output["RegionId"].equals(source["product/region"])
    )

    results["No exact duplicate source records"] = (
        source.duplicated().sum() == 0
    )

    results["No exact duplicate output records"] = (
        output.duplicated().sum() == 0
    )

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
    print(f"Unique ResourceIds: {output['ResourceId'].nunique()}")
    print(f"Source duplicate rows: {source.duplicated().sum()}")
    print(f"Output duplicate rows: {output.duplicated().sum()}")

    passed_count = sum(results.values())
    total_count = len(results)

    print("\n===== FINAL RESULT =====")
    print(f"Passed: {passed_count}/{total_count}")
    print(f"Failed: {total_count - passed_count}/{total_count}")

    if all(results.values()):
        print("All implemented validation checks passed.")
    else:
        raise AssertionError("One or more validation checks failed.")

    print(
        "\nNote: This is a partially mapped candidate, "
        "not a fully FOCUS 1.0 compliant dataset."
    )


if __name__ == "__main__":
    main()
