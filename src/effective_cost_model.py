
"""FinOpsFlow - Evidence-aware EffectiveCost model."""

from pathlib import Path
import json
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent

AWS_FILE = BASE_DIR / "data/processed/aws_focus_normalized.csv"
AZURE_FILE = BASE_DIR / "data/processed/azure_focus_normalized.csv"

INPUT_FILE = BASE_DIR / "data/processed/effective_cost_model_inputs.csv"
OUTPUT_FILE = BASE_DIR / "data/processed/effective_cost_model_output.csv"
SUMMARY_FILE = BASE_DIR / "data/processed/effective_cost_model_summary.json"


def load_data():
    if not AWS_FILE.exists():
        raise FileNotFoundError(f"AWS file missing: {AWS_FILE}")

    if not AZURE_FILE.exists():
        raise FileNotFoundError(f"Azure file missing: {AZURE_FILE}")

    aws = pd.read_csv(AWS_FILE)
    azure = pd.read_csv(AZURE_FILE)

    required = ["ProviderName", "BilledCost", "ChargeCategory"]

    for name, df in [("AWS", aws), ("Azure", azure)]:
        missing = [c for c in required if c not in df.columns]
        if missing:
            raise ValueError(f"{name} missing columns: {missing}")

    aws["SourceRowNumber"] = range(1, len(aws) + 1)
    azure["SourceRowNumber"] = range(1, len(azure) + 1)

    return pd.concat([aws, azure], ignore_index=True)



def load_model_inputs():
    columns = [
        "ProviderName",
        "SourceRowNumber",
        "EffectiveCostRule",
        "EvidenceChargeCategory",
        "ReducedRateCost",
        "AmortizedCommitmentCost",
        "AllocatedEffectiveCost",
        "EvidenceReference",
    ]

    if not INPUT_FILE.exists():
        print("No explicit EffectiveCost inputs found.")
        return pd.DataFrame(columns=columns)

    inputs = pd.read_csv(INPUT_FILE)

    # Backward compatibility with older input files.
    if "EvidenceChargeCategory" not in inputs.columns:
        inputs["EvidenceChargeCategory"] = None

    missing = [c for c in columns if c not in inputs.columns]

    if missing:
        raise ValueError(f"Input file missing columns: {missing}")

    return inputs[columns].copy()



def calculate_effective_cost(data, inputs):
    result = data.copy()

    result["BilledCost"] = pd.to_numeric(
        result["BilledCost"], errors="coerce"
    )

    if result["BilledCost"].isna().any():
        raise ValueError("BilledCost contains missing or invalid values.")

    # Default is an unverified estimate, not a verified FOCUS calculation.
    result["EffectiveCost"] = result["BilledCost"]
    result["EffectiveCostMethod"] = "SOURCE_COST_ESTIMATE"
    result["EvidenceStatus"] = "NOT_VERIFIED_NO_ADJUSTMENT_EVIDENCE"
    result["EvidenceReference"] = None

    if inputs.empty:
        result.loc[
            result["ChargeCategory"].isna(),
            "EvidenceStatus"
        ] = "SOURCE_CHARGE_CATEGORY_UNAVAILABLE"

        return result

    if inputs.duplicated(
        ["ProviderName", "SourceRowNumber"]
    ).any():
        raise ValueError("Duplicate model input row keys found.")

    rules = {
        "USAGE": ["Usage"],
        "FUTURE_COMMITMENT_PURCHASE": ["Purchase"],
        "UNRELATED_CREDIT_OR_ADJUSTMENT": ["Credit", "Adjustment"],
        "DEPENDENT_TAX": ["Tax"],
    }

    numeric_columns = [
        "ReducedRateCost",
        "AmortizedCommitmentCost",
        "AllocatedEffectiveCost",
    ]

    for column in numeric_columns:
        inputs[column] = pd.to_numeric(
            inputs[column], errors="coerce"
        )

    for _, item in inputs.iterrows():

        provider = str(item["ProviderName"]).strip()
        row_number = int(item["SourceRowNumber"])
        rule = str(item["EffectiveCostRule"]).strip()
        category_value = item["EvidenceChargeCategory"]

        category = (
            str(category_value).strip()
            if pd.notna(category_value) and str(category_value).strip()
            else None
        )
        evidence = item["EvidenceReference"]

        mask = (
            result["ProviderName"].astype(str).eq(provider)
            & result["SourceRowNumber"].eq(row_number)
        )

        if mask.sum() != 1:
            raise ValueError(
                f"Invalid source row: {provider}, {row_number}"
            )

        if rule not in rules:
            raise ValueError(f"Unsupported rule: {rule}")

        source_category = result.loc[
            mask, "ChargeCategory"
        ].iloc[0]

        if category is None and pd.notna(source_category):
            category = str(source_category).strip()

        if category not in rules[rule]:
            raise ValueError(
                f"Rule {rule} does not support category {category}"
            )

        if pd.isna(evidence) or not str(evidence).strip():
            raise ValueError("EvidenceReference is compulsory.")

        if (
            pd.notna(source_category)
            and str(source_category).strip() != category
        ):
            raise ValueError(
                "Evidence category conflicts with source."
            )

        billed_cost = float(
            result.loc[mask, "BilledCost"].iloc[0]
        )

        if rule == "USAGE":
            reduced = item["ReducedRateCost"]
            amortized = item["AmortizedCommitmentCost"]

            if pd.isna(reduced) or pd.isna(amortized):
                raise ValueError(
                    "USAGE requires both cost inputs."
                )

            effective_cost = float(reduced) + float(amortized)

        elif rule == "FUTURE_COMMITMENT_PURCHASE":
            effective_cost = 0.0

        elif rule == "UNRELATED_CREDIT_OR_ADJUSTMENT":
            effective_cost = billed_cost

        else:
            allocated = item["AllocatedEffectiveCost"]

            if pd.isna(allocated):
                raise ValueError(
                    "DEPENDENT_TAX requires AllocatedEffectiveCost."
                )

            effective_cost = float(allocated)

        result.loc[mask, "EffectiveCost"] = effective_cost
        result.loc[mask, "EffectiveCostMethod"] = rule
        result.loc[mask, "EvidenceStatus"] = "EXPLICIT_INPUT_APPLIED"
        result.loc[mask, "EvidenceReference"] = str(evidence).strip()

    return result


def run():

    print("Loading normalized AWS and Azure data...")

    data = load_data()

    print(f"Loaded records: {len(data):,}")

    print("Loading EffectiveCost model inputs...")

    inputs = load_model_inputs()

    print(f"Explicit input rows: {len(inputs):,}")

    print("Calculating EffectiveCost...")

    result = calculate_effective_cost(data, inputs)

    if len(result) != len(data):
        raise ValueError("Record count mismatch.")

    if result["EffectiveCost"].isna().any():
        raise ValueError("EffectiveCost contains null values.")

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    result.to_csv(OUTPUT_FILE, index=False)

    summary = {
        "total_records": int(len(result)),
        "effective_cost_nulls": int(
            result["EffectiveCost"].isna().sum()
        ),
        "effective_cost_total": float(
            result["EffectiveCost"].sum()
        ),
        "provider_counts": {
            str(k): int(v)
            for k, v in result["ProviderName"].value_counts().items()
        },
        "method_counts": {
            str(k): int(v)
            for k, v in result["EffectiveCostMethod"].value_counts().items()
        },
        "evidence_status_counts": {
            str(k): int(v)
            for k, v in result["EvidenceStatus"].value_counts().items()
        },
        "explicit_input_rows": int(len(inputs)),
        "conformance_status": "NOT_ESTABLISHED",
    }

    SUMMARY_FILE.write_text(
        json.dumps(summary, indent=4),
        encoding="utf-8"
    )

    print("\nEffectiveCost model validation: PASSED")
    print(f"Output: {OUTPUT_FILE}")
    print(f"Summary: {SUMMARY_FILE}")
    print(f"Records: {len(result):,}")
    print(
        f"EffectiveCost nulls: "
        f"{result['EffectiveCost'].isna().sum():,}"
    )

    print("\nEvidence status:")
    print(
        result["EvidenceStatus"].value_counts().to_string()
    )


if __name__ == "__main__":
    run()
