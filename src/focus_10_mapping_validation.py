"""Evidence-based FOCUS 1.0 mandatory-field gap audit.

Reads source headers and validates a narrowly supported AWS ChargeCategory
crosswalk against observed source values. This is not the official FOCUS
Validator and does not modify source data.
"""
from pathlib import Path
import json

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
SOURCES = {
    "AWS": BASE_DIR / "data" / "aws" / "aws_cur_mock.csv",
    "Microsoft": BASE_DIR / "data" / "raw" / "azure_billing_1m.csv",
}
OUTPUT_JSON = BASE_DIR / "data" / "processed" / "focus_10_mapping_validation.json"
OUTPUT_CSV = BASE_DIR / "data" / "processed" / "focus_10_mandatory_field_matrix.csv"

MANDATORY_FIELDS = [
    "BilledCost", "BillingAccountId", "BillingAccountName", "BillingCurrency",
    "BillingPeriodEnd", "BillingPeriodStart", "ChargeCategory", "ChargeClass",
    "ChargeDescription", "ChargePeriodEnd", "ChargePeriodStart", "ContractedCost",
    "EffectiveCost", "InvoiceIssuer", "ListCost", "PricingQuantity", "PricingUnit",
    "Provider", "Publisher", "ServiceCategory", "ServiceName",
]

# Conservative mapping register. Candidate status never implies semantic proof.
FIELD_REGISTER = {
    "AWS": {
        "BilledCost": ("PROJECT_ASSUMPTION", "lineItem/UnblendedCost",
                       "Interim synthetic estimate only; not proven FOCUS BilledCost semantics."),
        "BillingAccountId": ("NOT_AVAILABLE", None,
                             "UsageAccountId alone does not establish payer/billing-account identity."),
        "BillingAccountName": ("NOT_AVAILABLE", None, "No billing account name field."),
        "BillingCurrency": ("PROJECT_ASSUMPTION", None, "USD is a project-level synthetic assumption; source has no currency field."),
        "BillingPeriodEnd": ("DIRECT_CANDIDATE", "bill/BillingPeriodEndDate", "Candidate date mapping; validate boundary/time-zone semantics."),
        "BillingPeriodStart": ("DIRECT_CANDIDATE", "bill/BillingPeriodStartDate", "Candidate date mapping; validate boundary/time-zone semantics."),
        "ChargeCategory": ("TRANSFORMATION_CANDIDATE", "lineItem/LineItemType", "Requires source-value crosswalk and allowed-value validation."),
        "ChargeClass": ("NOT_AVAILABLE", None, "No source field establishes correction/adjustment class."),
        "ChargeDescription": ("TRANSFORMATION_CANDIDATE", "lineItem/UsageType", "UsageType is descriptive evidence but is not accepted as a complete description without review."),
        "ChargePeriodEnd": ("NOT_AVAILABLE", None, "No per-charge end timestamp in the source."),
        "ChargePeriodStart": ("NOT_AVAILABLE", None, "No per-charge start timestamp in the source."),
        "ContractedCost": ("NOT_AVAILABLE", None, "No contracted-rate cost or equivalent pricing evidence."),
        "EffectiveCost": ("PROJECT_ASSUMPTION", "lineItem/UnblendedCost", "Interim synthetic estimate only; no commitment/amortization evidence proves FOCUS EffectiveCost."),
        "InvoiceIssuer": ("NOT_AVAILABLE", None, "No invoice issuer field."),
        "ListCost": ("NOT_AVAILABLE", None, "No list price/cost field."),
        "PricingQuantity": ("NOT_AVAILABLE", None, "UsageAmount is consumed quantity, not established as pricing quantity."),
        "PricingUnit": ("NOT_AVAILABLE", None, "No pricing unit field."),
        "Provider": ("PROJECT_ASSUMPTION", None, "AWS assigned from dataset identity; not a source-column mapping."),
        "Publisher": ("NOT_AVAILABLE", None, "No publisher field or validated crosswalk."),
        "ServiceCategory": ("NOT_AVAILABLE", None, "No service-category field or validated taxonomy crosswalk."),
        "ServiceName": ("DIRECT_CANDIDATE", "product/servicecode", "Candidate service mapping; semantic review remains required."),
    },
    "Microsoft": {
        "BilledCost": ("DIRECT_CANDIDATE", "BilledCost", "Source field exists; confirm exact FOCUS BilledCost scope."),
        "BillingAccountId": ("DIRECT_CANDIDATE", "BillingAccountId", "Direct-name candidate; validate identifier semantics."),
        "BillingAccountName": ("NOT_AVAILABLE", None, "No billing account name field."),
        "BillingCurrency": ("DIRECT_CANDIDATE", "BillingCurrency", "Source currency exists; validate ISO format and row-level values."),
        "BillingPeriodEnd": ("NOT_AVAILABLE", None, "No billing-period end field; charge-period end is not interchangeable."),
        "BillingPeriodStart": ("NOT_AVAILABLE", None, "No billing-period start field; charge-period start is not interchangeable."),
        "ChargeCategory": ("NOT_AVAILABLE", None, "No explicit charge-category field or validated crosswalk."),
        "ChargeClass": ("NOT_AVAILABLE", None, "No source field establishes correction/adjustment class."),
        "ChargeDescription": ("NOT_AVAILABLE", None, "ServiceName is not assumed to be a complete charge description."),
        "ChargePeriodEnd": ("DIRECT_CANDIDATE", "ChargePeriodEnd", "Direct-name candidate; validate timestamp and interval semantics."),
        "ChargePeriodStart": ("DIRECT_CANDIDATE", "ChargePeriodStart", "Direct-name candidate; validate timestamp and interval semantics."),
        "ContractedCost": ("NOT_AVAILABLE", None, "No contracted-rate cost or equivalent pricing evidence."),
        "EffectiveCost": ("PROJECT_ASSUMPTION", "BilledCost", "Interim no-adjustment estimate only; source has no discount/commitment evidence."),
        "InvoiceIssuer": ("NOT_AVAILABLE", None, "No invoice issuer field."),
        "ListCost": ("NOT_AVAILABLE", None, "No list price/cost field."),
        "PricingQuantity": ("NOT_AVAILABLE", None, "UsageQuantity is consumed quantity, not established as pricing quantity."),
        "PricingUnit": ("NOT_AVAILABLE", None, "UsageUnit is not established as FOCUS PricingUnit."),
        "Provider": ("DIRECT_CANDIDATE", "ProviderName", "Candidate provider mapping; validate FOCUS Provider semantics."),
        "Publisher": ("NOT_AVAILABLE", None, "No publisher field or validated crosswalk."),
        "ServiceCategory": ("NOT_AVAILABLE", None, "No service-category field or validated taxonomy crosswalk."),
        "ServiceName": ("DIRECT_CANDIDATE", "ServiceName", "Direct-name candidate; validate FOCUS service naming semantics."),
    },
}

# FOCUS 1.0 ChargeCategory allowed values.
FOCUS_CHARGE_CATEGORIES = {"Usage", "Purchase", "Tax", "Credit", "Adjustment"}
AWS_CHARGE_CATEGORY_CROSSWALK = {
    "Usage": "Usage",
}


def validate_aws_charge_category(path: Path) -> dict:
    """Validate every observed AWS LineItemType against the explicit crosswalk."""
    observed = set()
    missing_values = 0
    rows = 0
    for chunk in pd.read_csv(path, usecols=["lineItem/LineItemType"], chunksize=100_000):
        series = chunk["lineItem/LineItemType"]
        rows += len(series)
        missing_values += int(series.isna().sum())
        observed.update(series.dropna().astype(str).unique())

    unmapped = sorted(observed - set(AWS_CHARGE_CATEGORY_CROSSWALK))
    mapped_values = {
        source_value: AWS_CHARGE_CATEGORY_CROSSWALK[source_value]
        for source_value in sorted(observed)
        if source_value in AWS_CHARGE_CATEGORY_CROSSWALK
    }
    all_values_mapped = missing_values == 0 and not unmapped and bool(observed)

    return {
        "status": "VERIFIED_TRANSFORMATION" if all_values_mapped else "TRANSFORMATION_CANDIDATE",
        "source_field": "lineItem/LineItemType",
        "observed_source_values": sorted(observed),
        "crosswalk": AWS_CHARGE_CATEGORY_CROSSWALK,
        "mapped_values_observed": mapped_values,
        "unmapped_source_values": unmapped,
        "null_source_values": missing_values,
        "rows_checked": rows,
        "result": (
            "All observed source values map to FOCUS allowed values."
            if all_values_mapped else
            "Crosswalk is incomplete or source values are null; review required."
        ),
    }


def audit_source(provider: str, path: Path) -> dict:
    if not path.exists():
        return {"provider": provider, "status": "FILE_NOT_FOUND", "file": str(path)}

    source_columns = list(pd.read_csv(path, nrows=0).columns)
    source_column_set = set(source_columns)
    fields = []

    for field in MANDATORY_FIELDS:
        status, source_field, reason = FIELD_REGISTER[provider][field]
        if source_field and source_field not in source_column_set:
            status = "NOT_AVAILABLE"
            reason = f"Configured source field '{source_field}' is absent from the source header. " + reason
        fields.append({
            "focus_field": field,
            "status": status,
            "source_field": source_field,
            "reason": reason,
        })

    transformation_evidence = {}
    if provider == "AWS" and "lineItem/LineItemType" in source_column_set:
        evidence = validate_aws_charge_category(path)
        transformation_evidence["ChargeCategory"] = evidence
        for field in fields:
            if field["focus_field"] == "ChargeCategory":
                field["status"] = evidence["status"]
                field["reason"] = evidence["result"] + " This verifies only the ChargeCategory crosswalk for observed rows, not full FOCUS conformance."

    status_counts = {}
    for field in fields:
        status_counts[field["status"]] = status_counts.get(field["status"], 0) + 1

    # Count rows in a streaming pass without loading the full million-row file.
    row_count = 0
    for chunk in pd.read_csv(path, usecols=[source_columns[0]], chunksize=100_000):
        row_count += len(chunk)

    return {
        "provider": provider,
        "status": "AUDITED",
        "file": str(path.relative_to(BASE_DIR)),
        "source_row_count": row_count,
        "source_column_count": len(source_columns),
        "source_columns": source_columns,
        "mandatory_field_count": len(MANDATORY_FIELDS),
        "status_counts": status_counts,
        "fields": fields,
        "transformation_evidence": transformation_evidence,
        "conformance": "NOT_ESTABLISHED",
    }


def main():
    results = [audit_source(provider, path) for provider, path in SOURCES.items()]
    report = {
        "specification": "FOCUS 1.0",
        "dataset": "Cost and Usage",
        "audit_type": "Mandatory-field evidence and gap register",
        "mandatory_field_count": len(MANDATORY_FIELDS),
        "focus_charge_category_allowed_values": sorted(FOCUS_CHARGE_CATEGORIES),
        "results": results,
        "conformance": "NOT_ESTABLISHED",
        "warning": (
            "DIRECT_CANDIDATE is not semantic proof. VERIFIED_TRANSFORMATION "
            "applies only to the explicitly tested crosswalk. PROJECT_ASSUMPTION "
            "is not provider evidence. This is not the official FOCUS Validator."
        ),
    }

    OUTPUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_JSON.write_text(json.dumps(report, indent=2), encoding="utf-8")

    matrix_rows = []
    for result in results:
        if result.get("status") != "AUDITED":
            continue
        for field in result["fields"]:
            matrix_rows.append({
                "Provider": result["provider"],
                "FOCUSField": field["focus_field"],
                "Status": field["status"],
                "SourceField": field["source_field"] or "",
                "Reason": field["reason"],
            })
    pd.DataFrame(matrix_rows).to_csv(OUTPUT_CSV, index=False)

    for result in results:
        print(f"\n{result['provider']} mandatory-field audit: {result['status']}")
        if result["status"] == "AUDITED":
            print(f"Source rows: {result['source_row_count']:,}")
            print(f"Source columns: {result['source_column_count']}")
            print("Status counts:", result["status_counts"])
            if result["transformation_evidence"]:
                print("ChargeCategory transformation evidence:")
                print(json.dumps(result["transformation_evidence"]["ChargeCategory"], indent=2))
            print("Not available:")
            for field in result["fields"]:
                if field["status"] == "NOT_AVAILABLE":
                    print(f"  - {field['focus_field']}: {field['reason']}")

    print("\nFOCUS conformance: NOT ESTABLISHED")
    print("JSON report:", OUTPUT_JSON)
    print("Field matrix:", OUTPUT_CSV)


if __name__ == "__main__":
    main()
