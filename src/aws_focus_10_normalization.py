
from pathlib import Path
import pandas as pd

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

SOURCE_FILE = BASE_DIR / "data" / "aws" / "aws_cur_mock_10000_backup.csv"
OUTPUT_FILE = BASE_DIR / "outputs" / "aws_focus_10k_candidate.csv"


def main():
    if not SOURCE_FILE.exists():
        raise FileNotFoundError(f"Source dataset not found: {SOURCE_FILE}")

    # Read original AWS dataset without modifying it
    df = pd.read_csv(SOURCE_FILE)

    # Create a separate candidate output
    normalized = pd.DataFrame()

    # Semantically supported FOCUS 1.0 mappings
    normalized["BillingPeriodStart"] = pd.to_datetime(
        df["bill/BillingPeriodStartDate"]
    )

    normalized["BillingPeriodEnd"] = pd.to_datetime(
        df["bill/BillingPeriodEndDate"]
    )

    normalized["ChargeCategory"] = df["lineItem/LineItemType"].map({
        "Usage": "Usage"
    })

    normalized["RegionId"] = df["product/region"]
    normalized["ResourceId"] = df["lineItem/ResourceId"]

    # Preserve AWS source fields where no confirmed FOCUS mapping exists
    normalized["AwsUsageAccountId"] = df["lineItem/UsageAccountId"].astype(str)
    normalized["AwsProductCode"] = df["lineItem/ProductCode"]
    normalized["AwsServiceCode"] = df["product/servicecode"]
    normalized["AwsUsageType"] = df["lineItem/UsageType"]
    normalized["AwsOperation"] = df["lineItem/Operation"]
    normalized["AwsUsageAmount"] = df["lineItem/UsageAmount"]
    normalized["AwsUnblendedRate"] = df["lineItem/UnblendedRate"]
    normalized["AwsUnblendedCost"] = df["lineItem/UnblendedCost"]
    normalized["AwsLineItemType"] = df["lineItem/LineItemType"]

    # Save candidate output separately
    normalized.to_csv(OUTPUT_FILE, index=False)

    print("\n===== AWS FOCUS 1.0 CANDIDATE NORMALIZATION =====")
    print(f"Source records     : {len(df)}")
    print(f"Output records     : {len(normalized)}")
    print(f"Source columns     : {len(df.columns)}")
    print(f"Output columns     : {len(normalized.columns)}")
    print(f"Output file        : {OUTPUT_FILE}")

    print("\n===== MAPPING CHECKS =====")
    print(
        "Billing period start preserved:",
        normalized["BillingPeriodStart"].equals(
            pd.to_datetime(df["bill/BillingPeriodStartDate"])
        )
    )
    print(
        "Billing period end preserved:",
        normalized["BillingPeriodEnd"].equals(
            pd.to_datetime(df["bill/BillingPeriodEndDate"])
        )
    )
    print(
        "Usage category mapped:",
        normalized["ChargeCategory"].notna().all()
    )
    print(
        "Region preserved:",
        normalized["RegionId"].equals(df["product/region"])
    )
    print(
        "Resource IDs preserved:",
        normalized["ResourceId"].equals(df["lineItem/ResourceId"])
    )

    print("\n===== COST HANDLING =====")
    print("BilledCost: NOT MAPPED")
    print("EffectiveCost: NOT MAPPED")
    print("AWS UnblendedCost: Preserved as source metadata")
    print("No cost values were fabricated.")

    print("\n===== FOCUS 1.0 LIMITATION =====")
    print("This is a partially mapped candidate dataset.")
    print("It is NOT a fully FOCUS 1.0 compliant dataset.")


if __name__ == "__main__":
    main()
