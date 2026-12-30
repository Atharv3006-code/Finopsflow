"""Evidence inventory for FOCUS 1.0 Conditional and Recommended columns.

This audit checks whether the current source headers contain candidate fields.
It does NOT decide applicability from absence/presence alone and is not a
FOCUS validator. Review feature applicability and semantic equivalence before
treating any Conditional column as required or not applicable.
"""
from pathlib import Path
import json
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
SOURCES = {
    "AWS": BASE_DIR / "data" / "aws" / "aws_cur_mock.csv",
    "Microsoft": BASE_DIR / "data" / "raw" / "azure_billing_1m.csv",
}
OUTPUT_DIR = BASE_DIR / "data" / "processed"
OUTPUT_JSON = OUTPUT_DIR / "focus_10_conditional_applicability_audit.json"
OUTPUT_CSV = OUTPUT_DIR / "focus_10_conditional_applicability_matrix.csv"

# Candidate names only. A match is not proof of FOCUS semantic equivalence.
CONDITIONAL = {
    "CommitmentDiscountCategory": {"AWS": [], "Microsoft": []},
    "CommitmentDiscountId": {"AWS": [], "Microsoft": []},
    "CommitmentDiscountName": {"AWS": [], "Microsoft": []},
    "CommitmentDiscountStatus": {"AWS": [], "Microsoft": []},
    "CommitmentDiscountType": {"AWS": [], "Microsoft": []},
    "ConsumedQuantity": {"AWS": ["lineItem/UsageAmount"], "Microsoft": ["UsageQuantity"]},
    "ConsumedUnit": {"AWS": [], "Microsoft": ["UsageUnit"]},
    "ContractedUnitPrice": {"AWS": ["lineItem/UnblendedRate"], "Microsoft": []},
    "ListUnitPrice": {"AWS": ["lineItem/UnblendedRate"], "Microsoft": []},
    "PricingCategory": {"AWS": [], "Microsoft": []},
    "RegionId": {"AWS": [], "Microsoft": []},
    "RegionName": {"AWS": ["product/region"], "Microsoft": ["Region"]},
    "ResourceId": {"AWS": ["lineItem/ResourceId"], "Microsoft": ["ResourceId"]},
    "ResourceName": {"AWS": [], "Microsoft": []},
    "ResourceType": {"AWS": [], "Microsoft": []},
    "SkuId": {"AWS": [], "Microsoft": []},
    "SkuPriceId": {"AWS": [], "Microsoft": []},
    "SubAccountId": {"AWS": ["lineItem/UsageAccountId"], "Microsoft": ["SubAccountId"]},
    "SubAccountName": {"AWS": [], "Microsoft": []},
    "Tags": {"AWS": [], "Microsoft": []},
}
RECOMMENDED = {
    "AvailabilityZone": {"AWS": [], "Microsoft": []},
    "ChargeFrequency": {"AWS": [], "Microsoft": []},
}


def inspect(provider, path, register, level):
    if not path.exists():
        raise FileNotFoundError(f"{provider} source not found: {path}")
    headers = list(pd.read_csv(path, nrows=0).columns)
    rows = []
    for field, provider_candidates in register.items():
        candidates = provider_candidates[provider]
        found = [name for name in candidates if name in headers]
        rows.append({
            "provider": provider,
            "focus_column": field,
            "feature_level": level,
            "candidate_source_fields": "; ".join(candidates),
            "matched_source_fields": "; ".join(found),
            "header_evidence_status": (
                "CANDIDATE_HEADER_FOUND_REVIEW_SEMANTICS"
                if found else "NO_CONFIGURED_HEADER_CANDIDATE_REVIEW_APPLICABILITY"
            ),
            "applicability_status": "UNDETERMINED_REQUIRES_FEATURE_EVIDENCE",
            "semantic_validation_status": "NOT_PERFORMED",
        })
    return headers, rows


def main():
    results = []
    headers_by_provider = {}
    for provider, path in SOURCES.items():
        headers, conditional_rows = inspect(provider, path, CONDITIONAL, "Conditional")
        _, recommended_rows = inspect(provider, path, RECOMMENDED, "Recommended")
        headers_by_provider[provider] = headers
        results.extend(conditional_rows + recommended_rows)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(results).to_csv(OUTPUT_CSV, index=False)
    report = {
        "specification_target": "FOCUS 1.0",
        "conditional_column_count": len(CONDITIONAL),
        "recommended_column_count": len(RECOMMENDED),
        "purpose": "Conservative source-header evidence inventory only.",
        "applicability_decision": "UNDETERMINED",
        "warning": (
            "A missing source header does not prove a Conditional feature is "
            "not applicable. A found header does not prove FOCUS semantic "
            "equivalence. Feature-level evidence and semantic validation are "
            "required before conformance decisions."
        ),
        "source_headers": headers_by_provider,
        "results": results,
        "outputs": {
            "json": str(OUTPUT_JSON.relative_to(BASE_DIR)),
            "csv": str(OUTPUT_CSV.relative_to(BASE_DIR)),
        },
    }
    OUTPUT_JSON.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("FOCUS 1.0 conditional/recommended evidence inventory: COMPLETE")
    print("Conditional columns:", len(CONDITIONAL))
    print("Recommended columns:", len(RECOMMENDED))
    print("Provider audits:", len(SOURCES))
    print("Applicability decisions: UNDETERMINED (requires feature evidence)")
    print("CSV:", OUTPUT_CSV)
    print("JSON:", OUTPUT_JSON)
    print("FOCUS 1.0 conformance remains NOT ESTABLISHED.")


if __name__ == "__main__":
    main()
