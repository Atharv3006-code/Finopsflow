
"""Evidence-based FOCUS 1.0 source mapping validation.

Reads AWS and Azure source CSVs without modifying them.
This is not an official FOCUS Validator.
"""

from pathlib import Path
import json
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent

SOURCES = {
    "AWS": BASE_DIR / "data/aws/aws_cur_mock.csv",
    "Microsoft": BASE_DIR / "data/raw/azure_billing_1m.csv",
}

DIRECT_MAPPINGS = {
    "AWS": {
        "BillingPeriodStart": "bill/BillingPeriodStartDate",
        "BillingPeriodEnd": "bill/BillingPeriodEndDate",
        "SubAccountId": "lineItem/UsageAccountId",
        "ConsumedQuantity": "lineItem/UsageAmount",
        "ServiceName": "product/servicecode",
        "ResourceId": "lineItem/ResourceId",
        "RegionName": "product/region",
    },
    "Microsoft": {
        "Provider": "ProviderName",
        "BillingAccountId": "BillingAccountId",
        "SubAccountId": "SubAccountId",
        "BilledCost": "BilledCost",
        "BillingCurrency": "BillingCurrency",
        "ChargePeriodStart": "ChargePeriodStart",
        "ChargePeriodEnd": "ChargePeriodEnd",
        "ConsumedQuantity": "UsageQuantity",
        "ConsumedUnit": "UsageUnit",
        "ServiceName": "ServiceName",
        "ResourceId": "ResourceId",
        "RegionName": "Region",
    },
}

UNRESOLVED_MANDATORY = {
    "AWS": [
        "BilledCost", "BillingAccountId", "BillingAccountName",
        "BillingCurrency", "ChargeCategory", "ChargeClass",
        "ChargeDescription", "ChargePeriodStart", "ChargePeriodEnd",
        "ContractedCost", "EffectiveCost", "InvoiceIssuer",
        "ListCost", "PricingQuantity", "PricingUnit", "Provider",
        "Publisher", "ServiceCategory",
    ],
    "Microsoft": [
        "BillingAccountName", "BillingPeriodStart", "BillingPeriodEnd",
        "ChargeCategory", "ChargeClass", "ChargeDescription",
        "ContractedCost", "EffectiveCost", "InvoiceIssuer",
        "ListCost", "PricingQuantity", "PricingUnit", "Publisher",
        "ServiceCategory",
    ],
}


def validate_source(provider, path):
    if not path.exists():
        return {
            "provider": provider,
            "status": "FILE_NOT_FOUND",
        }

    mappings = DIRECT_MAPPINGS[provider]
    results = {}

    total_rows = 0
    source_columns = None
    null_counts = {}
    dtypes = {}
    numeric_min = {}
    numeric_max = {}
    unique_values = {}

    # Include AWS LineItemType for ChargeCategory evidence.
    profile_fields = list(mappings.values())

    if provider == "AWS":
        profile_fields.append("lineItem/LineItemType")

    for chunk in pd.read_csv(path, chunksize=100_000):
        total_rows += len(chunk)

        if source_columns is None:
            source_columns = list(chunk.columns)

        for source_field in profile_fields:
            if source_field not in chunk.columns:
                continue

            series = chunk[source_field]

            null_counts[source_field] = (
                null_counts.get(source_field, 0)
                + int(series.isna().sum())
            )
            dtypes[source_field] = str(series.dtype)

            if pd.api.types.is_numeric_dtype(series):
                minimum = series.min()
                maximum = series.max()

                if pd.notna(minimum):
                    numeric_min[source_field] = min(
                        numeric_min.get(source_field, minimum),
                        minimum,
                    )

                if pd.notna(maximum):
                    numeric_max[source_field] = max(
                        numeric_max.get(source_field, maximum),
                        maximum,
                    )

            if pd.api.types.is_string_dtype(series) or pd.api.types.is_object_dtype(series):
                values = set(
                    series.dropna().astype(str).unique()
                )
                unique_values.setdefault(
                    source_field, set()
                ).update(values)

    for target, source in mappings.items():
        if source not in source_columns:
            results[target] = {
                "source_field": source,
                "status": "UNRESOLVED",
                "reason": "Source column not found.",
            }
            continue

        nulls = null_counts.get(source, 0)

        results[target] = {
            "source_field": source,
            "status": "PROVISIONAL",
            "dtype": dtypes.get(source),
            "null_count": nulls,
            "null_percentage": round(
                nulls / total_rows * 100, 4
            ),
            "reason": (
                "Source field exists and was profiled. "
                "FOCUS semantic equivalence still requires review."
            ),
        }

        if source in numeric_min:
            results[target]["minimum"] = numeric_min[source]
            results[target]["maximum"] = numeric_max[source]

        if source in unique_values and len(unique_values[source]) <= 20:
            results[target]["observed_values"] = sorted(
                unique_values[source]
            )

    # AWS ChargeCategory: record source values, but do not
    # assume they are valid FOCUS ChargeCategory values.
    if provider == "AWS":
        source = "lineItem/LineItemType"

        if source in source_columns:
            values = sorted(unique_values.get(source, set()))

           

            results["ChargeCategory"] = {
                "source_field": source,
                "status": "PROVISIONAL",
                "observed_values": values,
                "reason": (
                    "Explicit FOCUS ChargeCategory crosswalk and "
                    "allowed-value validation are still required."
                ),
            }

    return {
        "provider": provider,
        "status": "PROFILED",
        "row_count": total_rows,
        "source_column_count": len(source_columns or []),
        "mappings": results,
        "unresolved_mandatory_columns": UNRESOLVED_MANDATORY[provider],
        "source_columns": source_columns or [],
    }


def main():
    results = [
        validate_source(provider, path)
        for provider, path in SOURCES.items()
    ]

    report = {
        "specification": "FOCUS 1.0",
        "dataset": "Cost and Usage",
        "validation_type": "Source mapping evidence validation",
        "results": results,
        "conformance": "NOT_ESTABLISHED",
        "warning": (
            "PROVISIONAL does not mean FOCUS semantic equivalence is proven. "
            "No missing values are synthesized. Source files are read-only "
            "inputs. This is not the official FOCUS Validator."
        ),
    }

    output = BASE_DIR / "data/processed/focus_10_mapping_validation.json"
    output.parent.mkdir(parents=True, exist_ok=True)

    json_report = json.dumps(
        report,
        indent=2,
        default=lambda x: (
            x.item() if hasattr(x, "item") else str(x)
        ),
    )

    output.write_text(json_report, encoding="utf-8")
    print(json_report)
    print(f"\nValidation report: {output}")


if __name__ == "__main__":
    main()
