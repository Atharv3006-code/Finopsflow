"""Audit AWS and Azure source headers against FOCUS 1.0 Cost and Usage.

This is a source-field gap audit, not the official FOCUS Validator.
It does not create or modify source datasets or the shared DuckDB.
"""
from pathlib import Path
import json
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
SOURCES = {
    "AWS": BASE_DIR / "data" / "aws" / "aws_cur_mock.csv",
    "Microsoft": BASE_DIR / "data" / "raw" / "azure_billing_1m.csv",
}

# FOCUS 1.0 Cost and Usage column IDs: 43 columns.
FOCUS_10_COLUMNS = [
    "AvailabilityZone", "BilledCost", "BillingAccountId", "BillingAccountName",
    "BillingCurrency", "BillingPeriodEnd", "BillingPeriodStart", "ChargeCategory",
    "ChargeClass", "ChargeDescription", "ChargeFrequency", "ChargePeriodEnd",
    "ChargePeriodStart", "CommitmentDiscountCategory", "CommitmentDiscountId",
    "CommitmentDiscountName", "CommitmentDiscountStatus", "CommitmentDiscountType",
    "ConsumedQuantity", "ConsumedUnit", "ContractedCost", "ContractedUnitPrice",
    "EffectiveCost", "InvoiceIssuer", "ListCost", "ListUnitPrice", "PricingCategory",
    "PricingQuantity", "PricingUnit", "Provider", "Publisher", "RegionId",
    "RegionName", "ResourceId", "ResourceName", "ResourceType", "ServiceCategory",
    "ServiceName", "SkuId", "SkuPriceId", "SubAccountId", "SubAccountName", "Tags",
]

# FOCUS 1.0 mandatory column IDs (presence is only one part of validation).
MANDATORY_COLUMNS = [
    "BilledCost", "BillingAccountId", "BillingAccountName", "BillingCurrency",
    "BillingPeriodEnd", "BillingPeriodStart", "ChargeCategory", "ChargeClass",
    "ChargeDescription", "ChargePeriodEnd", "ChargePeriodStart", "ContractedCost",
    "EffectiveCost", "InvoiceIssuer", "ListCost", "PricingQuantity", "PricingUnit",
    "Provider", "Publisher", "ServiceCategory", "ServiceName",
]

# Candidate direct mappings only. Cost semantics and conditional rules still
# require manual/value-level verification before a mapping can be accepted.
SOURCE_MAPPINGS = {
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

    source_columns = set(pd.read_csv(path, nrows=0).columns)
    candidates = SOURCE_MAPPINGS[provider]
    mapped = {
        target: source for target, source in candidates.items()
        if source in source_columns
    }
    missing_source_fields = {
        target: source for target, source in candidates.items()
        if source not in source_columns
    }
    supported_mandatory = sorted(set(mapped).intersection(MANDATORY_COLUMNS))
    unsupported_mandatory = sorted(set(MANDATORY_COLUMNS) - set(supported_mandatory))

    return {
        "provider": provider,
        "file": str(path),
        "status": "AUDITED",
        "source_column_count": len(source_columns),
        "focus_1_0_column_count": len(FOCUS_10_COLUMNS),
        "candidate_direct_mappings_found": mapped,
        "candidate_source_fields_not_found": missing_source_fields,
        "mandatory_columns_with_candidate_source_fields": supported_mandatory,
        "mandatory_columns_without_candidate_source_fields": unsupported_mandatory,
        "conformance": "NOT_ESTABLISHED",
    }


def main():
    results = [audit_source(provider, path) for provider, path in SOURCES.items()]
    report = {
        "specification": "FOCUS 1.0",
        "dataset": "Cost and Usage",
        "official_column_count": len(FOCUS_10_COLUMNS),
        "mandatory_column_count": len(MANDATORY_COLUMNS),
        "results": results,
        "warning": (
            "This is a source-header gap audit, not an official FOCUS Validator. "
            "Candidate mappings need semantic and value-level verification. "
            "No missing values are synthesized."
        ),
    }
    output = BASE_DIR / "data" / "processed" / "focus_10_source_audit.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    print(f"\nAudit report: {output}")


if __name__ == "__main__":
    main()
