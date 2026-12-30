"""Evidence-based FOCUS 1.0 mandatory-field gap audit.

Reads source headers and evaluates an explicit, conservative mapping register.
A candidate or project assumption is not treated as a verified FOCUS mapping.
This is not the official FOCUS Validator and does not modify source data.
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

# FOCUS 1.0 mandatory columns for Cost and Usage.
MANDATORY_FIELDS = [
    "BilledCost", "BillingAccountId", "BillingAccountName", "BillingCurrency",
    "BillingPeriodEnd", "BillingPeriodStart", "ChargeCategory", "ChargeClass",
    "ChargeDescription", "ChargePeriodEnd", "ChargePeriodStart", "ContractedCost",
    "EffectiveCost", "InvoiceIssuer", "ListCost", "PricingQuantity", "PricingUnit",
    "Provider", "Publisher", "ServiceCategory", "ServiceName",
]

# status values:
# DIRECT_CANDIDATE: source field exists, but semantic equivalence needs validation.
# TRANSFORMATION_CANDIDATE: source field exists, but an explicit crosswalk is needed.
# PROJECT_ASSUMPTION: populated by a documented synthetic assumption, not source evidence.
# NOT_AVAILABLE: no supported source field/derivation is present in the current input.
# The source_field is checked against the actual CSV header before reporting.
FIELD_REGISTER = {
    "AWS": {
        "BilledCost": ("PROJECT_ASSUMPTION", "lineItem/UnblendedCost",
                       "Used only as an interim synthetic estimate for this Usage-only mock; not proven FOCUS BilledCost semantics."),
        "BillingAccountId": ("NOT_AVAILABLE", None,
                             "The source has UsageAccountId only; payer/billing-account identity cannot be derived safely."),
        "BillingAccountName": ("NOT_AVAILABLE", None, "No billing account name field."),
        "BillingCurrency": ("PROJECT_ASSUMPTION", None,
                            "USD is a project-level synthetic assumption; the AWS source has no currency field."),
        "BillingPeriodEnd": ("DIRECT_CANDIDATE", "bill/BillingPeriodEndDate",
                             "Candidate date mapping; validate boundary/time-zone semantics."),
        "BillingPeriodStart": ("DIRECT_CANDIDATE", "bill/BillingPeriodStartDate",
                               "Candidate date mapping; validate boundary/time-zone semantics."),
        "ChargeCategory": ("TRANSFORMATION_CANDIDATE", "lineItem/LineItemType",
                           "Requires explicit source-value to FOCUS ChargeCategory crosswalk and allowed-value checks."),
        "ChargeClass": ("NOT_AVAILABLE", None, "No source field establishes correction/adjustment class."),
        "ChargeDescription": ("TRANSFORMATION_CANDIDATE", "lineItem/UsageType",
                              "UsageType may contribute descriptive text but is not accepted as a complete FOCUS description mapping."),
        "ChargePeriodEnd": ("NOT_AVAILABLE", None, "No per-charge end timestamp in the 13-column source."),
        "ChargePeriodStart": ("NOT_AVAILABLE", None, "No per-charge start timestamp in the 13-column source."),
        "ContractedCost": ("NOT_AVAILABLE", None, "No contracted-rate cost or equivalent pricing evidence."),
        "EffectiveCost": ("PROJECT_ASSUMPTION", "lineItem/UnblendedCost",
                          "Interim synthetic estimate only; no amortization/commitment evidence proves FOCUS EffectiveCost."),
        "InvoiceIssuer": ("NOT_AVAILABLE", None, "No invoice issuer field."),
        "ListCost": ("NOT_AVAILABLE", None, "No list price/cost field."),
        "PricingQuantity": ("NOT_AVAILABLE", None,
                            "UsageAmount is consumed quantity; it is not assumed to be FOCUS PricingQuantity."),
        "PricingUnit": ("NOT_AVAILABLE", None, "No pricing unit field."),
        "Provider": ("PROJECT_ASSUMPTION", None,
                     "AWS is assigned from source-dataset identity; semantic mapping is not source-column evidence."),
        "Publisher": ("NOT_AVAILABLE", None, "No publisher field or validated publisher crosswalk."),
        "ServiceCategory": ("NOT_AVAILABLE", None, "No service-category field or validated taxonomy crosswalk."),
        "ServiceName": ("DIRECT_CANDIDATE", "product/servicecode",
                        "Candidate service identifier/name mapping; semantic review remains required."),
    },
    "Microsoft": {
        "BilledCost": ("DIRECT_CANDIDATE", "BilledCost",
                       "Source field exists; confirm exact FOCUS BilledCost scope and adjustment semantics."),
        "BillingAccountId": ("DIRECT_CANDIDATE", "BillingAccountId",
                             "Direct-name candidate; validate account identifier semantics."),
        "BillingAccountName": ("NOT_AVAILABLE", None, "No billing account name field."),
        "BillingCurrency": ("DIRECT_CANDIDATE", "BillingCurrency",
                            "Source currency is present; validate ISO currency format and row-level values."),
        "BillingPeriodEnd": ("NOT_AVAILABLE", None, "No billing-period end field; charge-period end is not interchangeable."),
        "BillingPeriodStart": ("NOT_AVAILABLE", None, "No billing-period start field; charge-period start is not interchangeable."),
        "ChargeCategory": ("NOT_AVAILABLE", None, "No explicit charge-category field or validated crosswalk."),
        "ChargeClass": ("NOT_AVAILABLE", None, "No source field establishes correction/adjustment class."),
        "ChargeDescription": ("NOT_AVAILABLE", None, "ServiceName is not assumed to be a complete charge description."),
        "ChargePeriodEnd": ("DIRECT_CANDIDATE", "ChargePeriodEnd",
                            "Direct-name candidate; validate timestamp format and interval semantics."),
        "ChargePeriodStart": ("DIRECT_CANDIDATE", "ChargePeriodStart",
                              "Direct-name candidate; validate timestamp format and interval semantics."),
        "ContractedCost": ("NOT_AVAILABLE", None, "No contracted-rate cost or equivalent pricing evidence."),
        "EffectiveCost": ("PROJECT_ASSUMPTION", "BilledCost",
                          "Interim no-adjustment estimate only; source has no discount/commitment amortization evidence."),
        "InvoiceIssuer": ("NOT_AVAILABLE", None, "No invoice issuer field."),
        "ListCost": ("NOT_AVAILABLE", None, "No list price/cost field."),
        "PricingQuantity": ("NOT_AVAILABLE", None,
                            "UsageQuantity is consumed quantity; it is not assumed to be FOCUS PricingQuantity."),
        "PricingUnit": ("NOT_AVAILABLE", None, "UsageUnit is not assumed to be FOCUS PricingUnit."),
        "Provider": ("DIRECT_CANDIDATE", "ProviderName",
                     "Candidate provider mapping; validate exact FOCUS Provider value semantics."),
        "Publisher": ("NOT_AVAILABLE", None, "No publisher field or validated publisher crosswalk."),
        "ServiceCategory": ("NOT_AVAILABLE", None, "No service-category field or validated taxonomy crosswalk."),
        "ServiceName": ("DIRECT_CANDIDATE", "ServiceName",
                        "Direct-name candidate; validate FOCUS service naming semantics."),
    },
}


def audit_source(provider: str, path: Path) -> dict:
    if not path.exists():
        return {"provider": provider, "status": "FILE_NOT_FOUND", "file": str(path)}

    source_columns = list(pd.read_csv(path, nrows=0).columns)
    source_column_set = set(source_columns)
    field_results = []

    for field in MANDATORY_FIELDS:
        declared_status, source_field, reason = FIELD_REGISTER[provider][field]
        if source_field and source_field not in source_column_set:
            status = "NOT_AVAILABLE"
            reason = f"Configured evidence field '{source_field}' is absent from the actual source header. " + reason
        else:
            status = declared_status

        field_results.append({
            "focus_field": field,
            "status": status,
            "source_field": source_field,
            "reason": reason,
        })

    counts = {}
    for item in field_results:
        counts[item["status"]] = counts.get(item["status"], 0) + 1

    return {
        "provider": provider,
        "status": "AUDITED",
        "file": str(path.relative_to(BASE_DIR)),
        "source_row_count": int(sum(1 for _ in open(path, encoding="utf-8", errors="replace")) - 1),
        "source_column_count": len(source_columns),
        "source_columns": source_columns,
        "mandatory_field_count": len(MANDATORY_FIELDS),
        "status_counts": counts,
        "fields": field_results,
        "conformance": "NOT_ESTABLISHED",
    }


def main():
    results = [audit_source(provider, path) for provider, path in SOURCES.items()]
    report = {
        "specification": "FOCUS 1.0",
        "dataset": "Cost and Usage",
        "audit_type": "Conservative mandatory-field evidence and gap register",
        "mandatory_field_count": len(MANDATORY_FIELDS),
        "results": results,
        "conformance": "NOT_ESTABLISHED",
        "warning": (
            "DIRECT_CANDIDATE and TRANSFORMATION_CANDIDATE are not verified mappings. "
            "PROJECT_ASSUMPTION values are not provider source evidence. "
            "NOT_AVAILABLE means no supported mapping is established for the current input. "
            "This report is not the official FOCUS Validator."
        ),
    }

    OUTPUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_JSON.write_text(json.dumps(report, indent=2), encoding="utf-8")

    rows = []
    for result in results:
        if result.get("status") != "AUDITED":
            continue
        for field in result["fields"]:
            rows.append({
                "Provider": result["provider"],
                "FOCUSField": field["focus_field"],
                "Status": field["status"],
                "SourceField": field["source_field"] or "",
                "Reason": field["reason"],
            })
    pd.DataFrame(rows).to_csv(OUTPUT_CSV, index=False)

    for result in results:
        print(f"\n{result['provider']} mandatory-field audit: {result['status']}")
        if result["status"] == "AUDITED":
            print(f"Source rows: {result['source_row_count']:,}")
            print(f"Source columns: {result['source_column_count']}")
            print("Status counts:", result["status_counts"])
            print("Not available:")
            for field in result["fields"]:
                if field["status"] == "NOT_AVAILABLE":
                    print(f"  - {field['focus_field']}: {field['reason']}")

    print("\nFOCUS conformance: NOT ESTABLISHED")
    print("JSON report:", OUTPUT_JSON)
    print("Field matrix:", OUTPUT_CSV)


if __name__ == "__main__":
    main()
