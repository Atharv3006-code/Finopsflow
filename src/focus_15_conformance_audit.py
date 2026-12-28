"""Audit source billing files against the FOCUS 1.5 Cost and Usage schema.

This is an audit, not a conformance validator. It never fabricates missing source
values and deliberately does not label the 17-column project staging output as
FOCUS-conformant.
"""
from pathlib import Path
import json
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
SOURCES = {
    "AWS": BASE_DIR / "data" / "aws" / "aws_cur_mock.csv",
    "Microsoft": BASE_DIR / "data" / "raw" / "azure_billing_1m.csv",
}

# Official FOCUS 1.5 Cost and Usage dataset column IDs (69).
FOCUS_15_COLUMNS = [
    "AllocatedMethodDetails", "AllocatedMethodId", "AllocatedResourceId",
    "AllocatedResourceName", "AllocatedServiceName", "AllocatedTags",
    "AvailabilityZone", "BilledCost", "BillingAccountId", "BillingAccountName",
    "BillingAccountType", "BillingCurrency", "BillingPeriodEnd",
    "BillingPeriodStart", "CapacityReservationId", "CapacityReservationStatus",
    "ChargeCategory", "ChargeClass", "ChargeDescription", "ChargeFrequency",
    "ChargePeriodEnd", "ChargePeriodStart", "CommitmentDiscountCategory",
    "CommitmentDiscountId", "CommitmentDiscountName", "CommitmentDiscountQuantity",
    "CommitmentDiscountStatus", "CommitmentDiscountType", "CommitmentDiscountUnit",
    "CommitmentProgramEligibilityDetails", "ConsumedQuantity", "ConsumedUnit",
    "ContractApplied", "ContractedCost", "ContractedUnitPrice", "CredentialId",
    "EffectiveCost", "HostProviderName", "InvoiceDetailId", "InvoiceId",
    "InvoiceIssuerName", "ListCost", "ListUnitPrice", "PricingCategory",
    "PricingCurrency", "PricingCurrencyContractedUnitPrice",
    "PricingCurrencyEffectiveCost", "PricingCurrencyListUnitPrice",
    "PricingQuantity", "PricingUnit", "PrincipalId", "RegionId", "RegionName",
    "RequesterDetails", "ResourceId", "ResourceName", "ResourceType",
    "ServiceCategory", "ServiceName", "ServiceProviderName", "ServiceSubcategory",
    "SkuId", "SkuMeter", "SkuPriceDetails", "SkuPriceId", "SubAccountId",
    "SubAccountName", "SubAccountType", "Tags",
]

# Mandatory columns in FOCUS 1.5 Cost and Usage. Nullability is evaluated
# separately by the official specification; this list is a presence audit.
MANDATORY_COLUMNS = [
    "BilledCost", "BillingAccountId", "BillingCurrency", "BillingPeriodEnd",
    "BillingPeriodStart", "ChargeCategory", "ChargePeriodEnd",
    "ChargePeriodStart", "ContractedCost", "EffectiveCost", "HostProviderName",
    "InvoiceIssuerName", "ListCost", "PricingQuantity", "PricingUnit",
    "ServiceCategory", "ServiceName", "ServiceProviderName",
]

# Only mappings that are directly supported by the known source schemas.
DIRECT_SOURCE_MAPPINGS = {
    "AWS": {
        "SubAccountId": "lineItem/UsageAccountId",
        "ConsumedQuantity": "lineItem/UsageAmount",
        "ServiceName": "product/servicecode",
        "ResourceId": "lineItem/ResourceId",
        "RegionName": "product/region",
        "BillingPeriodStart": "bill/BillingPeriodStartDate",
        "BillingPeriodEnd": "bill/BillingPeriodEndDate",
        "ChargePeriodStart": "lineItem/UsageStartDate",
        "ChargePeriodEnd": "lineItem/UsageEndDate",
    },
    "Microsoft": {
        "BillingAccountId": "BillingAccountId",
        "SubAccountId": "SubAccountId",
        "ServiceName": "ServiceName",
        "ResourceId": "ResourceId",
        "RegionName": "Region",
        "ConsumedQuantity": "UsageQuantity",
        "ConsumedUnit": "UsageUnit",
        "ChargePeriodStart": "ChargePeriodStart",
        "ChargePeriodEnd": "ChargePeriodEnd",
        "BillingCurrency": "BillingCurrency",
        "BilledCost": "BilledCost",
    },
}


def audit_source(provider: str, path: Path) -> dict:
    if not path.exists():
        return {"provider": provider, "file": str(path), "status": "FILE_NOT_FOUND"}

    frame = pd.read_csv(path, nrows=0)
    source_columns = set(frame.columns)
    mapping = DIRECT_SOURCE_MAPPINGS[provider]
    mapped = {
        focus_col: source_col
        for focus_col, source_col in mapping.items()
        if source_col in source_columns
    }
    missing_source_fields = {
        focus_col: source_col
        for focus_col, source_col in mapping.items()
        if source_col not in source_columns
    }

    # Determine whether each mandatory FOCUS column has a defensible source
    # mapping. Merely creating a blank output column does not satisfy this.
    supported_mandatory = sorted(set(mapped).intersection(MANDATORY_COLUMNS))
    unsupported_mandatory = sorted(set(MANDATORY_COLUMNS) - set(supported_mandatory))

    return {
        "provider": provider,
        "file": str(path),
        "status": "AUDITED",
        "source_columns": len(source_columns),
        "focus_15_columns_required": len(FOCUS_15_COLUMNS),
        "directly_mapped_columns": mapped,
        "source_fields_missing_from_file": missing_source_fields,
        "mandatory_columns_with_direct_source_mapping": supported_mandatory,
        "mandatory_columns_without_direct_source_mapping": unsupported_mandatory,
        "conformance": "NOT_ESTABLISHED",
    }


def main():
    results = [audit_source(provider, path) for provider, path in SOURCES.items()]
    report = {
        "specification": "FOCUS 1.5",
        "dataset": "Cost and Usage",
        "official_column_count": len(FOCUS_15_COLUMNS),
        "mandatory_column_count": len(MANDATORY_COLUMNS),
        "results": results,
        "warning": (
            "This source-field audit is not an official FOCUS Validator result. "
            "No missing values are synthesized. A complete conformance decision "
            "requires value-level rules, operating-model conditions, and official validation."
        ),
    }
    output = BASE_DIR / "data" / "processed" / "focus_15_source_audit.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    print(f"\nAudit report: {output}")


if __name__ == "__main__":
    main()
