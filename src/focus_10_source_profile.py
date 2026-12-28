"""Profile existing AWS and Azure billing CSVs for FOCUS 1.0 mapping review.

This read-only diagnostic scans the full input files in chunks. It reports
headers, row counts, null counts, observed data types, numeric/date ranges,
and small samples of low-cardinality descriptive values. It does not modify
source files or the shared DuckDB.
"""
from pathlib import Path
import json

import pandas as pd
from pandas.api.types import is_numeric_dtype

BASE_DIR = Path(__file__).resolve().parent.parent
SOURCES = {
    "AWS": BASE_DIR / "data" / "aws" / "aws_cur_mock.csv",
    "Microsoft": BASE_DIR / "data" / "raw" / "azure_billing_1m.csv",
}
OUTPUT_FILE = BASE_DIR / "data" / "processed" / "focus_10_source_profile.json"
CHUNK_SIZE = 100_000
MAX_CATEGORY_SAMPLES = 12

CATEGORY_HINTS = (
    "lineitemtype", "service", "region", "currency", "unit",
    "category", "class", "frequency", "provider", "publisher",
    "pricing", "charge",
)
NUMERIC_HINTS = ("cost", "rate", "amount", "quantity", "price")
DATE_HINTS = ("date", "periodstart", "periodend", "timestamp", "starttime", "endtime")
SENSITIVE_NAME_HINTS = ("accountid", "resourceid", "invoiceid", "skuid", "tag")


def should_sample_categories(column_name: str) -> bool:
    name = column_name.lower().replace("/", "").replace("_", "")
    if any(token in name for token in SENSITIVE_NAME_HINTS):
        return False
    return any(token in name for token in CATEGORY_HINTS)


def profile_source(provider: str, path: Path) -> dict:
    if not path.exists():
        return {
            "provider": provider,
            "file": str(path),
            "status": "FILE_NOT_FOUND",
        }

    column_profiles = {}
    row_count = 0

    for chunk in pd.read_csv(path, chunksize=CHUNK_SIZE, low_memory=False):
        row_count += len(chunk)

        for column in chunk.columns:
            series = chunk[column]

            if column not in column_profiles:
                column_profiles[column] = {
                    "dtype_first_chunk": str(series.dtype),
                    "null_count": 0,
                    "numeric_min": None,
                    "numeric_max": None,
                    "datetime_min": None,
                    "datetime_max": None,
                    "sample_values": [],
                }

            profile = column_profiles[column]
            profile["null_count"] += int(series.isna().sum())
            name = column.lower().replace("/", "").replace("_", "")

            if any(token in name for token in NUMERIC_HINTS):
                numeric = pd.to_numeric(series, errors="coerce").dropna()
                if not numeric.empty:
                    current_min = float(numeric.min())
                    current_max = float(numeric.max())
                    if profile["numeric_min"] is None or current_min < profile["numeric_min"]:
                        profile["numeric_min"] = current_min
                    if profile["numeric_max"] is None or current_max > profile["numeric_max"]:
                        profile["numeric_max"] = current_max

            if any(token in name for token in DATE_HINTS):
                dates = pd.to_datetime(series, errors="coerce", utc=True).dropna()
                if not dates.empty:
                    current_min = dates.min().isoformat()
                    current_max = dates.max().isoformat()
                    if profile["datetime_min"] is None or current_min < profile["datetime_min"]:
                        profile["datetime_min"] = current_min
                    if profile["datetime_max"] is None or current_max > profile["datetime_max"]:
                        profile["datetime_max"] = current_max

            if should_sample_categories(column) and len(profile["sample_values"]) < MAX_CATEGORY_SAMPLES:
                existing = set(profile["sample_values"])
                for value in series.dropna().astype(str).unique():
                    if value not in existing:
                        profile["sample_values"].append(value[:100])
                        existing.add(value)
                    if len(profile["sample_values"]) >= MAX_CATEGORY_SAMPLES:
                        break

    for profile in column_profiles.values():
        profile["null_percentage"] = (
            round(profile["null_count"] * 100 / row_count, 4) if row_count else None
        )

    return {
        "provider": provider,
        "file": str(path),
        "status": "PROFILED",
        "row_count": row_count,
        "column_count": len(column_profiles),
        "columns": column_profiles,
    }


def main():
    results = [profile_source(provider, path) for provider, path in SOURCES.items()]
    report = {
        "specification_target": "FOCUS 1.0",
        "purpose": "Read-only source profiling; not a FOCUS conformance validator.",
        "chunk_size": CHUNK_SIZE,
        "results": results,
        "warning": (
            "Observed source fields and values are evidence for mapping review, "
            "not automatic proof of FOCUS semantic equivalence. No values are synthesized."
        ),
    }

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")

    for result in results:
        print(f"\n{result['provider']}: {result['status']}")
        if result["status"] == "PROFILED":
            print(f"Rows: {result['row_count']:,}")
            print(f"Columns: {result['column_count']}")
            for name, details in result["columns"].items():
                print(
                    f"  {name}: dtype={details['dtype_first_chunk']}, "
                    f"nulls={details['null_count']:,} "
                    f"({details['null_percentage']}%)"
                )

    print(f"\nSource profile report: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
