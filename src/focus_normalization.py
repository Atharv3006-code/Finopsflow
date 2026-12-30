"""
Normalize the project's synthetic AWS CUR and Azure billing samples.

Important: the source samples do not contain complete provider discount/commitment
evidence. EffectiveCost below is therefore a documented synthetic-model estimate,
not a provider-reported value and not proof of FOCUS conformance.
"""

import json
from pathlib import Path

import pandas as pd

# --------------------------------------------------
# 1. PROJECT PATHS AND EXPLICIT SYNTHETIC ASSUMPTIONS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

AWS_FILE = BASE_DIR / "data" / "aws" / "aws_cur_mock.csv"
AZURE_FILE = BASE_DIR / "data" / "raw" / "azure_billing_1m.csv"

OUTPUT_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# These are project-level assumptions for the synthetic sample only.
# They must not be described as values supplied by the cloud providers.
AWS_SYNTHETIC_CURRENCY = "USD"
AWS_ASSUMPTION = (
    "The 10,000-row synthetic AWS sample contains Usage rows only and exposes "
    "UsageAmount, UnblendedRate and UnblendedCost. For this sample only, the "
    "model assumes no separate discounts, credits, taxes or commitment "
    "amortization. Therefore UnblendedCost is used as the synthetic "
    "BilledCost and EffectiveCost estimate. This is not a general AWS CUR mapping."
)
AZURE_ASSUMPTION = (
    "The synthetic Azure sample supplies BilledCost and BillingCurrency but "
    "does not supply discount, reservation or savings-plan allocation details. "
    "For this sample only, the model assumes BilledCost already represents the "
    "full usage cost with no separate amortization adjustment. Therefore "
    "EffectiveCost is set equal to BilledCost as a synthetic estimate. "
    "This assumption is not independently verified from provider source fields."
)

# --------------------------------------------------
# 2. COMMON TARGET SCHEMA
# --------------------------------------------------

COMMON_COLUMNS = [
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


# --------------------------------------------------
# 3. AWS NORMALIZATION
# --------------------------------------------------

def normalize_aws():
    print("Reading AWS billing data...")
    df = pd.read_csv(AWS_FILE, low_memory=False)

    required = [
        "lineItem/UsageAccountId",
        "lineItem/UsageAmount",
        "lineItem/UnblendedRate",
        "lineItem/UnblendedCost",
        "lineItem/LineItemType",
        "bill/BillingPeriodStartDate",
        "bill/BillingPeriodEndDate",
        "product/region",
        "product/servicecode",
        "lineItem/ResourceId",
    ]
    missing = [column for column in required if column not in df.columns]
    if missing:
        raise ValueError(f"AWS source is missing required columns: {missing}")

    if not df["lineItem/LineItemType"].eq("Usage").all():
        raise ValueError(
            "AWS synthetic cost assumption only supports Usage rows. "
            "Found non-Usage LineItemType values."
        )

    usage = pd.to_numeric(df["lineItem/UsageAmount"], errors="coerce")
    rate = pd.to_numeric(df["lineItem/UnblendedRate"], errors="coerce")
    source_cost = pd.to_numeric(df["lineItem/UnblendedCost"], errors="coerce")

    if usage.isna().any() or rate.isna().any() or source_cost.isna().any():
        raise ValueError("AWS usage, rate or UnblendedCost contains invalid values.")

    calculated_cost = usage * rate
    if not (source_cost.sub(calculated_cost).abs() <= 1e-5).all():
        raise ValueError("AWS UnblendedCost does not reconcile to UsageAmount × UnblendedRate.")

    normalized = pd.DataFrame(index=df.index)
    normalized["ProviderName"] = "AWS"
    # The full-dataset audit verified every observed LineItemType as Usage.
    normalized["ChargeCategory"] = df["lineItem/LineItemType"].map({"Usage": "Usage"})
    if normalized["ChargeCategory"].isna().any():
        raise ValueError("AWS ChargeCategory crosswalk produced unmapped or null values.")

    # The sample has only one account identifier; payer/linked-account
    # hierarchy is not available, so BillingAccountId remains unresolved.
    normalized["BillingAccountId"] = pd.NA
    normalized["SubAccountId"] = df["lineItem/UsageAccountId"].astype("string")

    normalized["ServiceName"] = df["product/servicecode"]
    normalized["ResourceId"] = df["lineItem/ResourceId"]
    normalized["RegionName"] = df["product/region"]
    normalized["ConsumedQuantity"] = usage
    normalized["ConsumedUnit"] = pd.NA

    normalized["BillingPeriodStart"] = pd.to_datetime(
        df["bill/BillingPeriodStartDate"], errors="coerce"
    )
    normalized["BillingPeriodEnd"] = pd.to_datetime(
        df["bill/BillingPeriodEndDate"], errors="coerce"
    )
    if normalized[["BillingPeriodStart", "BillingPeriodEnd"]].isna().any().any():
        raise ValueError("AWS billing-period dates contain missing or invalid values.")
    if (normalized["BillingPeriodStart"] > normalized["BillingPeriodEnd"]).any():
        raise ValueError("AWS billing-period start occurs after billing-period end.")

    # The source does not expose per-charge timestamps.
    normalized["ChargePeriodStart"] = pd.NaT
    normalized["ChargePeriodEnd"] = pd.NaT

    # Explicit synthetic project assumption; not present in AWS source columns.
    normalized["BillingCurrency"] = AWS_SYNTHETIC_CURRENCY

    # Synthetic sample assumption: Usage-only rows, with no separate discounts,
    # credits, taxes or commitment amortization.
    normalized["BilledCost"] = source_cost
    normalized["EffectiveCost"] = source_cost

    normalized["SourceCost"] = source_cost
    normalized["SourceCostType"] = "UnblendedCost"

    return normalized[COMMON_COLUMNS]


# --------------------------------------------------
# 4. AZURE NORMALIZATION
# --------------------------------------------------

def normalize_azure():
    print("Reading Azure billing data...")
    df = pd.read_csv(AZURE_FILE, low_memory=False)

    required = [
        "BillingAccountId",
        "SubAccountId",
        "ProviderName",
        "ServiceName",
        "ResourceId",
        "Region",
        "UsageQuantity",
        "UsageUnit",
        "BillingCurrency",
        "BilledCost",
        "ChargePeriodStart",
        "ChargePeriodEnd",
    ]
    missing = [column for column in required if column not in df.columns]
    if missing:
        raise ValueError(f"Azure source is missing required columns: {missing}")

    billed_cost = pd.to_numeric(df["BilledCost"], errors="coerce")
    if billed_cost.isna().any():
        raise ValueError("Azure BilledCost contains missing or invalid values.")

    normalized = pd.DataFrame(index=df.index)
    if df["ProviderName"].isna().any() or not df["ProviderName"].eq("Microsoft").all():
        raise ValueError("Azure ProviderName contains missing or unexpected values.")

    consumed_quantity = pd.to_numeric(df["UsageQuantity"], errors="coerce")
    if consumed_quantity.isna().any():
        raise ValueError("Azure UsageQuantity contains missing or invalid values.")

    charge_start = pd.to_datetime(df["ChargePeriodStart"], errors="coerce")
    charge_end = pd.to_datetime(df["ChargePeriodEnd"], errors="coerce")
    if charge_start.isna().any() or charge_end.isna().any():
        raise ValueError("Azure charge-period timestamps contain missing or invalid values.")
    if (charge_start > charge_end).any():
        raise ValueError("Azure charge-period start occurs after charge-period end.")

    currency = df["BillingCurrency"].astype("string").str.strip()
    if currency.isna().any() or currency.eq("").any():
        raise ValueError("Azure BillingCurrency contains missing or blank values.")

    normalized["ProviderName"] = df["ProviderName"]
    # Azure source has no explicit ChargeCategory or validated crosswalk.
    normalized["ChargeCategory"] = pd.NA
    normalized["BillingAccountId"] = df["BillingAccountId"]
    normalized["SubAccountId"] = df["SubAccountId"]
    normalized["ServiceName"] = df["ServiceName"]
    normalized["ResourceId"] = df["ResourceId"]
    normalized["RegionName"] = df["Region"]
    normalized["ConsumedQuantity"] = consumed_quantity
    normalized["ConsumedUnit"] = df["UsageUnit"]

    # Billing-period boundaries are not supplied by this source.
    normalized["BillingPeriodStart"] = pd.NaT
    normalized["BillingPeriodEnd"] = pd.NaT

    normalized["ChargePeriodStart"] = charge_start
    normalized["ChargePeriodEnd"] = charge_end

    normalized["BillingCurrency"] = currency
    normalized["BilledCost"] = billed_cost

    # Synthetic no-adjustment assumption; not independently verified from
    # provider discount/commitment fields because those fields are absent.
    normalized["EffectiveCost"] = billed_cost
    normalized["SourceCost"] = billed_cost
    normalized["SourceCostType"] = "BilledCost"

    return normalized[COMMON_COLUMNS]


# --------------------------------------------------
# 5. SAVE OUTPUTS AND ASSUMPTION MANIFEST
# --------------------------------------------------

def main():
    aws_data = normalize_aws()
    azure_data = normalize_azure()

    aws_output = OUTPUT_DIR / "aws_focus_normalized.csv"
    azure_output = OUTPUT_DIR / "azure_focus_normalized.csv"
    assumptions_output = OUTPUT_DIR / "focus_normalization_assumptions.json"

    aws_data.to_csv(aws_output, index=False)
    azure_data.to_csv(azure_output, index=False)

    manifest = {
        "model_type": "synthetic_normalization_assumptions",
        "focus_conformance_status": "NOT_ESTABLISHED",
        "warning": (
            "EffectiveCost values are synthetic estimates based on explicit "
            "project assumptions, not provider-reported FOCUS values."
        ),
        "AWS": {
            "currency_assumption": AWS_SYNTHETIC_CURRENCY,
            "effective_cost_assumption": AWS_ASSUMPTION,
            "source_cost_field": "lineItem/UnblendedCost",
            "charge_category": {
                "source_field": "lineItem/LineItemType",
                "crosswalk": {"Usage": "Usage"},
                "validation": "All source values checked; only Usage observed.",
            },
            "reconciliation": "UsageAmount * UnblendedRate checked within 1e-5",
        },
        "Azure": {
            "effective_cost_assumption": AZURE_ASSUMPTION,
            "source_cost_field": "BilledCost",
            "charge_category": "Not available; source has no explicit field or validated crosswalk.",
        },
        "outputs": {
            "aws": str(aws_output.relative_to(BASE_DIR)),
            "azure": str(azure_output.relative_to(BASE_DIR)),
        },
    }
    assumptions_output.write_text(
        json.dumps(manifest, indent=2), encoding="utf-8"
    )

    for provider, data in (("AWS", aws_data), ("Azure", azure_data)):
        print(f"\n{provider} NORMALIZATION")
        print("------------------------------")
        print("Rows:", len(data))
        print("Columns:", len(data.columns))
        print("BilledCost nulls:", data["BilledCost"].isna().sum())
        print("EffectiveCost nulls:", data["EffectiveCost"].isna().sum())
        print("Currency nulls:", data["BillingCurrency"].isna().sum())
        print("BilledCost total:", data["BilledCost"].sum())
        print("EffectiveCost total:", data["EffectiveCost"].sum())

    print("\nNormalization outputs:")
    print(aws_output)
    print(azure_output)
    print("Assumption manifest:", assumptions_output)
    print("\nNOTE: Synthetic estimates only; FOCUS conformance is NOT ESTABLISHED.")


if __name__ == "__main__":
    main()
