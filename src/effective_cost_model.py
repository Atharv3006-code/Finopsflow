"""FinOpsFlow - evidence-aware EffectiveCost calculation.

Important:
- SOURCE_COST_ESTIMATE is a fallback, not a verified FOCUS EffectiveCost.
- Explicit adjustments are accepted only when an input row supplies a category,
  a supported rule, the required numeric values, and an evidence reference.
- EvidenceReference is recorded for audit; this script does not independently
  authenticate external evidence.
- FOCUS conformance remains NOT_ESTABLISHED unless separately demonstrated.
"""

from pathlib import Path
import json
import math

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent

AWS_FILE = BASE_DIR / "data" / "processed" / "aws_focus_normalized.csv"
AZURE_FILE = BASE_DIR / "data" / "processed" / "azure_focus_normalized.csv"

INPUT_FILE = BASE_DIR / "data" / "processed" / "effective_cost_model_inputs.csv"
OUTPUT_FILE = BASE_DIR / "data" / "processed" / "effective_cost_model_output.csv"
SUMMARY_FILE = BASE_DIR / "data" / "processed" / "effective_cost_model_summary.json"

INPUT_COLUMNS = [
    "ProviderName",
    "SourceRowNumber",
    "EffectiveCostRule",
    "EvidenceChargeCategory",
    "ReducedRateCost",
    "AmortizedCommitmentCost",
    "AllocatedEffectiveCost",
    "EvidenceReference",
]

RULE_CATEGORIES = {
    "USAGE": {"Usage"},
    "FUTURE_COMMITMENT_PURCHASE": {"Purchase"},
    "UNRELATED_CREDIT_OR_ADJUSTMENT": {"Credit", "Adjustment"},
    "DEPENDENT_TAX": {"Tax"},
}


def load_data():
    """Load normalized provider data and assign stable per-file row numbers."""
    frames = []

    for provider, path in (("AWS", AWS_FILE), ("Microsoft", AZURE_FILE)):
        if not path.exists():
            raise FileNotFoundError(f"{provider} normalized file missing: {path}")

        frame = pd.read_csv(path)

        required = {"ProviderName", "BilledCost", "ChargeCategory"}
        missing = sorted(required - set(frame.columns))
        if missing:
            raise ValueError(f"{provider} file missing columns: {missing}")

        if frame.empty:
            raise ValueError(f"{provider} normalized file is empty.")

        if frame["ProviderName"].isna().any():
            raise ValueError(f"{provider} file contains null ProviderName values.")

        actual_providers = set(frame["ProviderName"].astype(str).str.strip())
        if actual_providers != {provider}:
            raise ValueError(
                f"{provider} file contains unexpected ProviderName values: "
                f"{sorted(actual_providers)}"
            )

        frame["SourceRowNumber"] = range(1, len(frame) + 1)
        frames.append(frame)

    data = pd.concat(frames, ignore_index=True)

    data["BilledCost"] = pd.to_numeric(data["BilledCost"], errors="coerce")
    if data["BilledCost"].isna().any():
        raise ValueError("BilledCost contains missing or non-numeric values.")
    if not data["BilledCost"].map(math.isfinite).all():
        raise ValueError("BilledCost contains infinite values.")

    if data.duplicated(["ProviderName", "SourceRowNumber"]).any():
        raise ValueError("Duplicate provider/source-row keys in normalized data.")

    return data


def load_model_inputs():
    """Load explicit model inputs; an absent file means no evidence-backed inputs."""
    if not INPUT_FILE.exists():
        INPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
        pd.DataFrame(columns=INPUT_COLUMNS).to_csv(INPUT_FILE, index=False)
        print(f"Created empty input template: {INPUT_FILE}")
        print("No evidence-backed adjustments supplied; source-cost estimates will be labelled unverified.")
        return pd.DataFrame(columns=INPUT_COLUMNS)

    inputs = pd.read_csv(INPUT_FILE)

    # Allow older files that predate this field, but do not infer a category
    # for source rows whose ChargeCategory is unavailable.
    if "EvidenceChargeCategory" not in inputs.columns:
        inputs["EvidenceChargeCategory"] = pd.NA

    missing = [column for column in INPUT_COLUMNS if column not in inputs.columns]
    if missing:
        raise ValueError(f"EffectiveCost input file missing columns: {missing}")

    return inputs[INPUT_COLUMNS].copy()


def _clean_text(value):
    if pd.isna(value):
        return None
    cleaned = str(value).strip()
    return cleaned if cleaned else None


def _finite_number(value, field_name, row_key):
    number = pd.to_numeric(pd.Series([value]), errors="coerce").iloc[0]
    if pd.isna(number) or not math.isfinite(float(number)):
        raise ValueError(f"{field_name} must be a finite number for {row_key}.")
    return float(number)


def calculate_effective_cost(data, inputs):
    """Calculate estimates by default and apply only structurally valid explicit inputs."""
    result = data.copy()

    # Default is deliberately labelled as an estimate. It is not a claim that
    # discounts or commitment amortization have been independently calculated.
    result["EffectiveCost"] = result["BilledCost"].astype(float)
    result["EffectiveCostMethod"] = "SOURCE_COST_ESTIMATE"
    result["EvidenceStatus"] = "NOT_VERIFIED_NO_ADJUSTMENT_EVIDENCE"
    result["EvidenceReference"] = pd.NA
    result["EffectiveCostBasis"] = "UNVERIFIED_SOURCE_COST_ESTIMATE"

    missing_category = result["ChargeCategory"].isna()
    result.loc[missing_category, "EvidenceStatus"] = "SOURCE_CHARGE_CATEGORY_UNAVAILABLE"

    if inputs.empty:
        return result

    inputs = inputs.copy()

    if inputs[["ProviderName", "SourceRowNumber", "EffectiveCostRule"]].isna().any().any():
        raise ValueError("ProviderName, SourceRowNumber and EffectiveCostRule are compulsory.")

    inputs["ProviderName"] = inputs["ProviderName"].astype(str).str.strip()
    inputs["EffectiveCostRule"] = inputs["EffectiveCostRule"].astype(str).str.strip().str.upper()

    row_numbers = pd.to_numeric(inputs["SourceRowNumber"], errors="coerce")
    if row_numbers.isna().any() or (row_numbers < 1).any():
        raise ValueError("SourceRowNumber must contain positive whole numbers.")
    if ((row_numbers % 1) != 0).any():
        raise ValueError("SourceRowNumber must contain positive whole numbers.")
    inputs["SourceRowNumber"] = row_numbers.astype(int)

    if inputs.duplicated(["ProviderName", "SourceRowNumber"]).any():
        raise ValueError("Duplicate model input keys found for ProviderName + SourceRowNumber.")

    for column in ("ReducedRateCost", "AmortizedCommitmentCost", "AllocatedEffectiveCost"):
        inputs[column] = pd.to_numeric(inputs[column], errors="coerce")

    for _, item in inputs.iterrows():
        provider = item["ProviderName"]
        row_number = int(item["SourceRowNumber"])
        rule = item["EffectiveCostRule"]
        row_key = f"{provider}, source row {row_number}"

        if rule not in RULE_CATEGORIES:
            raise ValueError(f"Unsupported EffectiveCostRule '{rule}' for {row_key}.")

        evidence = _clean_text(item["EvidenceReference"])
        if evidence is None:
            raise ValueError(f"EvidenceReference is compulsory for {row_key}.")

        evidence_category = _clean_text(item["EvidenceChargeCategory"])
        if evidence_category is None:
            raise ValueError(
                f"EvidenceChargeCategory is compulsory for explicit input {row_key}."
            )

        mask = (
            result["ProviderName"].astype(str).eq(provider)
            & result["SourceRowNumber"].eq(row_number)
        )
        if int(mask.sum()) != 1:
            raise ValueError(f"Input does not identify exactly one source row: {row_key}.")

        allowed_categories = RULE_CATEGORIES[rule]
        if evidence_category not in allowed_categories:
            raise ValueError(
                f"Rule {rule} does not support evidence category "
                f"'{evidence_category}' for {row_key}."
            )

        source_category = _clean_text(result.loc[mask, "ChargeCategory"].iloc[0])
        if source_category is not None and source_category != evidence_category:
            raise ValueError(
                f"Evidence category '{evidence_category}' conflicts with source "
                f"category '{source_category}' for {row_key}."
            )

        billed_cost = float(result.loc[mask, "BilledCost"].iloc[0])

        if rule == "USAGE":
            reduced = _finite_number(item["ReducedRateCost"], "ReducedRateCost", row_key)
            amortized = _finite_number(
                item["AmortizedCommitmentCost"], "AmortizedCommitmentCost", row_key
            )
            effective_cost = reduced + amortized

        elif rule == "FUTURE_COMMITMENT_PURCHASE":
            effective_cost = 0.0

        elif rule == "UNRELATED_CREDIT_OR_ADJUSTMENT":
            effective_cost = billed_cost

        else:  # DEPENDENT_TAX
            effective_cost = _finite_number(
                item["AllocatedEffectiveCost"], "AllocatedEffectiveCost", row_key
            )

        if not math.isfinite(effective_cost):
            raise ValueError(f"Calculated EffectiveCost is not finite for {row_key}.")

        result.loc[mask, "EffectiveCost"] = effective_cost
        result.loc[mask, "EffectiveCostMethod"] = rule
        result.loc[mask, "EvidenceStatus"] = "EXPLICIT_INPUT_APPLIED"
        result.loc[mask, "EvidenceReference"] = evidence
        result.loc[mask, "EffectiveCostBasis"] = "EVIDENCE_REFERENCED_INPUT"

    return result


def validate_output(data, expected_rows):
    """Validate row integrity and the evidence labels before writing outputs."""
    required = {
        "ProviderName", "SourceRowNumber", "BilledCost", "EffectiveCost",
        "EffectiveCostMethod", "EvidenceStatus", "EvidenceReference",
        "EffectiveCostBasis",
    }
    missing = sorted(required - set(data.columns))
    if missing:
        raise ValueError(f"EffectiveCost output is missing audit columns: {missing}")

    if len(data) != expected_rows:
        raise ValueError(
            f"Record count changed: expected {expected_rows:,}, got {len(data):,}."
        )
    if data["EffectiveCost"].isna().any():
        raise ValueError("EffectiveCost contains null values.")

    numeric_cost = pd.to_numeric(data["EffectiveCost"], errors="coerce")
    if numeric_cost.isna().any() or not numeric_cost.map(math.isfinite).all():
        raise ValueError("EffectiveCost contains non-numeric or non-finite values.")
    if data.duplicated(["ProviderName", "SourceRowNumber"]).any():
        raise ValueError("Duplicate ProviderName + SourceRowNumber keys in output.")
    if data["EvidenceStatus"].isna().any() or data["EffectiveCostBasis"].isna().any():
        raise ValueError("Evidence status/basis fields contain null values.")

    explicit = data["EvidenceStatus"].eq("EXPLICIT_INPUT_APPLIED")
    explicit_refs = data.loc[explicit, "EvidenceReference"].map(_clean_text)
    if explicit_refs.isna().any():
        raise ValueError("Explicit-input rows must retain a non-empty EvidenceReference.")
    if not data.loc[explicit, "EffectiveCostBasis"].eq("EVIDENCE_REFERENCED_INPUT").all():
        raise ValueError("Explicit-input rows have an inconsistent EffectiveCostBasis.")

    fallback = ~explicit
    if not data.loc[fallback, "EffectiveCostBasis"].eq("UNVERIFIED_SOURCE_COST_ESTIMATE").all():
        raise ValueError("Fallback rows must be labelled as unverified source-cost estimates.")
    return True


def build_summary(data, result, inputs):
    provider_totals = {}
    for provider, group in result.groupby("ProviderName", dropna=False):
        provider_totals[str(provider)] = {
            "records": int(len(group)),
            "billed_cost_total": float(group["BilledCost"].sum()),
            "effective_cost_total": float(group["EffectiveCost"].sum()),
        }

    return {
        "total_records": int(len(result)),
        "effective_cost_nulls": int(result["EffectiveCost"].isna().sum()),
        "billed_cost_total": float(result["BilledCost"].sum()),
        "effective_cost_total": float(result["EffectiveCost"].sum()),
        "provider_summary": provider_totals,
        "method_counts": {
            str(key): int(value)
            for key, value in result["EffectiveCostMethod"].value_counts().items()
        },
        "evidence_status_counts": {
            str(key): int(value)
            for key, value in result["EvidenceStatus"].value_counts().items()
        },
        "effective_cost_basis_counts": {
            str(key): int(value)
            for key, value in result["EffectiveCostBasis"].value_counts().items()
        },
        "fallback_estimate_rows": int(
            result["EffectiveCostBasis"].eq("UNVERIFIED_SOURCE_COST_ESTIMATE").sum()
        ),
        "evidence_referenced_input_rows": int(
            result["EffectiveCostBasis"].eq("EVIDENCE_REFERENCED_INPUT").sum()
        ),
        "explicit_input_rows": int(len(inputs)),
        "explicit_input_evidence_references_recorded": int(
            result["EvidenceStatus"].eq("EXPLICIT_INPUT_APPLIED").sum()
        ),
        "evidence_independently_authenticated": False,
        "conformance_status": "NOT_ESTABLISHED",
        "interpretation": (
            "SOURCE_COST_ESTIMATE rows copy BilledCost and are not verified "
            "FOCUS EffectiveCost calculations. Explicit inputs are evidence-referenced "
            "but their external evidence is not authenticated by this script."
        ),
    }


def run():
    print("Loading normalized AWS and Azure data...")
    data = load_data()
    print(f"Loaded records: {len(data):,}")

    print("Loading EffectiveCost model inputs...")
    inputs = load_model_inputs()
    print(f"Explicit input rows: {len(inputs):,}")

    print("Calculating EffectiveCost...")
    result = calculate_effective_cost(data, inputs)
    validate_output(result, expected_rows=len(data))

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(OUTPUT_FILE, index=False)

    summary = build_summary(data, result, inputs)
    SUMMARY_FILE.write_text(json.dumps(summary, indent=4), encoding="utf-8")

    print("\nEffectiveCost model processing validation: PASSED")
    print("Evidence-label validation: PASSED")
    print("FOCUS conformance: NOT ESTABLISHED")
    print(f"Output: {OUTPUT_FILE}")
    print(f"Summary: {SUMMARY_FILE}")
    print(f"Records: {len(result):,}")
    print(f"EffectiveCost nulls: {result['EffectiveCost'].isna().sum():,}")
    print("\nEvidence status:")
    print(result["EvidenceStatus"].value_counts().to_string())


if __name__ == "__main__":
    run()
