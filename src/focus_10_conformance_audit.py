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
        "Provider": "ProviderName",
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


# These require an explicit transformation/crosswalk rather than a direct rename.
TRANSFORMATION_MAPPINGS = {
    "AWS": {
        "ChargeCategory": {
            "source": "lineItem/LineItemType",
            "rule": "Translate source line-item types to FOCUS ChargeCategory; validate all observed values.",
        },
    },
    "Microsoft": {},
}

# Dataset provenance can be a candidate for Provider, but must be semantically reviewed.
CONSTANT_CANDIDATES = {
    "AWS": {"Provider": "AWS (source dataset identity; validate Provider semantics)"},
    "Microsoft": {},
}


def audit_source(provider: str, path: Path):
    if not path.exists():
        return {"provider": provider, "file": str(path), "status": "FILE_NOT_FOUND"}

    source_column_list = list(pd.read_csv(path, nrows=0).columns)
    source_columns = set(source_column_list)
    candidates = SOURCE_MAPPINGS[provider]
    mapped = {
        target: source for target, source in candidates.items()
        if source in source_columns
    }
    missing_source_fields = {
        target: source for target, source in candidates.items()
        if source not in source_columns
    }

    transformations = TRANSFORMATION_MAPPINGS[provider]
    transformations_found = {
        target: details for target, details in transformations.items()
        if details["source"] in source_columns
    }
    transformations_missing = {
        target: details for target, details in transformations.items()
        if details["source"] not in source_columns
    }
    constants = CONSTANT_CANDIDATES[provider]

    direct_mandatory = sorted(set(mapped).intersection(MANDATORY_COLUMNS))
    transformed_mandatory = sorted(set(transformations_found).intersection(MANDATORY_COLUMNS))
    constant_mandatory = sorted(set(constants).intersection(MANDATORY_COLUMNS))
    any_candidate = set(direct_mandatory) | set(transformed_mandatory) | set(constant_mandatory)
    without_configured_candidate = sorted(set(MANDATORY_COLUMNS) - any_candidate)

    return {
        "provider": provider,
        "file": str(path),
        "status": "AUDITED",
        "source_column_count": len(source_columns),
        "source_columns": source_column_list,
        "focus_1_0_column_count": len(FOCUS_10_COLUMNS),
        "candidate_direct_mappings_found": mapped,
        "candidate_source_fields_not_found": missing_source_fields,
        "candidate_transformation_mappings_found": transformations_found,
        "candidate_transformation_source_fields_not_found": transformations_missing,
        "candidate_constant_mappings": constants,
        "mandatory_columns_with_direct_candidates": direct_mandatory,
        "mandatory_columns_with_transformation_candidates": transformed_mandatory,
        "mandatory_columns_with_constant_candidates": constant_mandatory,
        "mandatory_columns_without_configured_candidates": without_configured_candidate,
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
            "Candidate lists are configured possibilities, not an exhaustive proof of source absence. "
            "Mappings need semantic and value-level verification. No missing values are synthesized."
        ),
    }
    output = BASE_DIR / "data" / "processed" / "focus_10_source_audit.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    print(f"\nAudit report: {output}")


if __name__ == "__main__":
    main()
