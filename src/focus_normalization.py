
import pandas as pd
from pathlib import Path

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

AWS_FILE = BASE_DIR / "data" / "aws" / "aws_cur_mock.csv"
AZURE_FILE = BASE_DIR / "data" / "raw" / "azure_billing_1m.csv"

OUTPUT_DIR = BASE_DIR / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. COMMON TARGET SCHEMA
# --------------------------------------------------

COMMON_COLUMNS = [
    "ProviderName",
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
    "SourceCostType"
]


# --------------------------------------------------
# 3. AWS NORMALIZATION
# --------------------------------------------------

def normalize_aws():

    print("Reading AWS billing data...")

    df = pd.read_csv(AWS_FILE)

    normalized = pd.DataFrame(index=df.index)

    normalized["ProviderName"] = "AWS"

    # AWS account hierarchy needs further verification
    normalized["BillingAccountId"] = pd.NA
    normalized["SubAccountId"] = (
        df["lineItem/UsageAccountId"].astype("string")
    )

    normalized["ServiceName"] = df["product/servicecode"]
    normalized["ResourceId"] = df["lineItem/ResourceId"]
    normalized["RegionName"] = df["product/region"]

    normalized["ConsumedQuantity"] = pd.to_numeric(
        df["lineItem/UsageAmount"], errors="coerce"
    )

    # AWS source does not contain an explicit usage unit
    normalized["ConsumedUnit"] = pd.NA

    normalized["BillingPeriodStart"] = pd.to_datetime(
        df["bill/BillingPeriodStartDate"], errors="coerce"
    )

    normalized["BillingPeriodEnd"] = pd.to_datetime(
        df["bill/BillingPeriodEndDate"], errors="coerce"
    )

    # Charge period mapping is not yet verified
    normalized["ChargePeriodStart"] = pd.NaT
    normalized["ChargePeriodEnd"] = pd.NaT

    # AWS currency is not available in the current source
    normalized["BillingCurrency"] = pd.NA

    # UnblendedCost is not automatically BilledCost
    normalized["BilledCost"] = pd.NA

    # Synthetic-data assumption: usage-only AWS records have no
    # separate commitment amortization or discount allocation.
    normalized["EffectiveCost"] = pd.to_numeric(
        df["lineItem/UnblendedCost"], errors="coerce"
    )

    # Preserve original AWS cost measure
    normalized["SourceCost"] = pd.to_numeric(
        df["lineItem/UnblendedCost"], errors="coerce"
    )

    normalized["SourceCostType"] = "UnblendedCost"

    return normalized[COMMON_COLUMNS]


# --------------------------------------------------
# 4. AZURE NORMALIZATION
# --------------------------------------------------

def normalize_azure():

    print("Reading Azure billing data...")

    df = pd.read_csv(AZURE_FILE)

    normalized = pd.DataFrame(index=df.index)

    normalized["ProviderName"] = df["ProviderName"]

    normalized["BillingAccountId"] = df["BillingAccountId"]
    normalized["SubAccountId"] = df["SubAccountId"]

    normalized["ServiceName"] = df["ServiceName"]
    normalized["ResourceId"] = df["ResourceId"]
    normalized["RegionName"] = df["Region"]

    normalized["ConsumedQuantity"] = pd.to_numeric(
        df["UsageQuantity"], errors="coerce"
    )

    normalized["ConsumedUnit"] = df["UsageUnit"]

    # Billing period fields are not available in this source
    normalized["BillingPeriodStart"] = pd.NaT
    normalized["BillingPeriodEnd"] = pd.NaT

    normalized["ChargePeriodStart"] = pd.to_datetime(
        df["ChargePeriodStart"], errors="coerce"
    )

    normalized["ChargePeriodEnd"] = pd.to_datetime(
        df["ChargePeriodEnd"], errors="coerce"
    )

    normalized["BillingCurrency"] = df["BillingCurrency"]

    normalized["BilledCost"] = pd.to_numeric(
        df["BilledCost"], errors="coerce"
    )

    # Synthetic-data assumption: pay-as-you-go Azure records have no
    # separate commitment amortization or discount allocation.
    normalized["EffectiveCost"] = pd.to_numeric(
        df["BilledCost"], errors="coerce"
    )

    normalized["SourceCost"] = normalized["BilledCost"]
    normalized["SourceCostType"] = "BilledCost"

    return normalized[COMMON_COLUMNS]


# --------------------------------------------------
# 5. SAVE NORMALIZED OUTPUTS
# --------------------------------------------------

def main():

    aws_data = normalize_aws()
    azure_data = normalize_azure()

    aws_output = OUTPUT_DIR / "aws_focus_normalized.csv"
    azure_output = OUTPUT_DIR / "azure_focus_normalized.csv"

    aws_data.to_csv(aws_output, index=False)
    azure_data.to_csv(azure_output, index=False)

    print("\nNORMALIZATION COMPLETED")
    print("------------------------------")

    print("AWS records:", len(aws_data))
    print("AWS columns:", len(aws_data.columns))

    print("Azure records:", len(azure_data))
    print("Azure columns:", len(azure_data.columns))

    print("\nAWS output:", aws_output)
    print("Azure output:", azure_output)


if __name__ == "__main__":
    main()
