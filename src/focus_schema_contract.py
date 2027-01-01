"""Canonical interim integration contract for FinOpsFlow.

This 18-column schema is an analytics staging contract, NOT the 43-column
FOCUS 1.0 Cost and Usage schema. Project assumptions must remain explicit.
"""
from typing import Final

SCHEMA_VERSION: Final = "finopsflow-interim-18-v1"
CONFORMANCE_STATUS: Final = "NOT_ESTABLISHED"

COMMON_COLUMNS: Final = [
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

EXPECTED_PROVIDER_COUNTS: Final = {"AWS": 10_000, "Microsoft": 1_000_000}
ALLOWED_CHARGE_CATEGORIES: Final = {
    "Usage", "Purchase", "Tax", "Credit", "Adjustment"
}
COST_COLUMNS: Final = ["BilledCost", "EffectiveCost", "SourceCost"]

# These are mandatory for the staging pipeline's integrity checks, not a
# declaration that these fields satisfy FOCUS 1.0 mandatory-field semantics.
STAGING_REQUIRED_COLUMNS: Final = [
    "ProviderName",
    "ChargeCategory",
    "BillingCurrency",
    "BilledCost",
    "EffectiveCost",
    "SourceCost",
    "SourceCostType",
]

COST_SEMANTIC_RULES: Final = {
    "AWS": {
        "source_field": "lineItem/UnblendedCost",
        "source_cost_type": "UnblendedCost",
        "effective_cost_status": "PROJECT_ASSUMPTION",
        "currency_status": "PROJECT_ASSUMPTION",
    },
    "Microsoft": {
        "source_field": "BilledCost",
        "source_cost_type": "BilledCost",
        "effective_cost_status": "PROJECT_ASSUMPTION",
        "currency_status": "SOURCE_FIELD",
    },
}
