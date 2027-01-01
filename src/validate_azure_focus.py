#!/usr/bin/env python3
"""
Read-only validation for Azure FOCUS 1.0 normalized Parquet output.

Run from the repository root:
    python src/validate_azure_focus.py

Optional custom paths:
    python src/validate_azure_focus.py \
        --source-csv data/raw/azure_billing_1m.csv \
        --normalized-parquet data/processed/azure_focus_normalized.parquet \
        --report docs/azure_focus_validation_results.json

This script uses an in-memory DuckDB connection. It does not open or modify
the project's shared DuckDB database, source CSV, or normalized Parquet file.
It writes only the JSON validation report (unless --report is omitted).
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import duckdb


def sql_path(path: Path) -> str:
    """Return an escaped absolute path suitable for a DuckDB SQL string."""
    return str(path.resolve()).replace("\\", "/").replace("'", "''")


def project_relative_path(path: Path, project_root: Path) -> str:
    """Return a stable project-relative path for JSON evidence."""
    try:
        return path.resolve().relative_to(project_root.resolve()).as_posix()
    except ValueError as exc:
        raise ValueError(
            f"Validation input must be inside the project root: {path}"
        ) from exc


def fetch_dicts(cursor: duckdb.DuckDBPyConnection) -> list[dict[str, Any]]:
    columns = [item[0] for item in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


def json_safe(value: Any) -> Any:
    """Convert DuckDB/Python values into JSON-compatible values."""
    if isinstance(value, dict):
        return {str(k): json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_safe(v) for v in value]
    if hasattr(value, "isoformat"):
        return value.isoformat()
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    return str(value)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run read-only Azure FOCUS normalization validation queries."
    )
    parser.add_argument(
        "--source-csv",
        type=Path,
        default=Path("data/raw/azure_billing_1m.csv"),
        help="Original Azure source CSV path.",
    )
    parser.add_argument(
        "--normalized-parquet",
        type=Path,
        default=Path("data/processed/azure_focus_normalized.parquet"),
        help="Normalized Parquet output path.",
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=Path("docs/azure_focus_validation_results.json"),
        help="JSON report path. Use --no-report to print only.",
    )
    parser.add_argument(
        "--no-report",
        action="store_true",
        help="Do not write a JSON report file.",
    )
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parents[1]
    source_csv = args.source_csv.resolve()
    parquet_file = args.normalized_parquet.resolve()

    missing = [str(p) for p in (source_csv, parquet_file) if not p.is_file()]
    if missing:
        print("ERROR: Required input file(s) not found:", file=sys.stderr)
        for item in missing:
            print(f"  - {item}", file=sys.stderr)
        print(
            "\nCreate the normalized Parquet file first, or pass the correct "
            "paths using --source-csv and --normalized-parquet.",
            file=sys.stderr,
        )
        return 2

    source_sql = sql_path(source_csv)
    parquet_sql = sql_path(parquet_file)

    con = duckdb.connect(database=":memory:")
    report: dict[str, Any] = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_csv": project_relative_path(source_csv, project_root),
        "normalized_parquet": project_relative_path(parquet_file, project_root),
        "database_mode": "in-memory (shared database untouched)",
        "checks": {},
        "results": {},
    }

    try:
        # Q01: normalized row count
        q01 = con.execute(
            f"SELECT COUNT(*) AS normalized_rows FROM read_parquet('{parquet_sql}')"
        ).fetchone()[0]
        report["results"]["Q01_normalized_row_count"] = {"normalized_rows": q01}

        # Q02: normalized output schema
        schema_rows = fetch_dicts(
            con.execute(f"DESCRIBE SELECT * FROM read_parquet('{parquet_sql}')")
        )
        report["results"]["Q02_output_schema"] = schema_rows
        output_columns = [row["column_name"] for row in schema_rows]

        # Q03: null counts
        null_fields = {
            "null_billing_account_id": "BillingAccountId",
            "null_sub_account_id": "SubAccountId",
            "null_provider_name": "ProviderName",
            "null_service_name": "ServiceName",
            "null_resource_id": "ResourceId",
            "null_region_name": "RegionName",
            "null_consumed_quantity": "ConsumedQuantity",
            "null_consumed_unit": "ConsumedUnit",
            "null_billing_currency": "BillingCurrency",
            "null_billed_cost": "BilledCost",
            "null_charge_period_start": "ChargePeriodStart",
            "null_charge_period_end": "ChargePeriodEnd",
        }
        missing_columns = [c for c in null_fields.values() if c not in output_columns]
        if missing_columns:
            raise RuntimeError(
                "Q03 cannot run; required normalized columns are missing: "
                + ", ".join(missing_columns)
            )
        q03_sql = ",\n".join(
            f"COUNT(*) FILTER (WHERE {column} IS NULL) AS {alias}"
            for alias, column in null_fields.items()
        )
        q03 = fetch_dicts(
            con.execute(
                f"SELECT {q03_sql} FROM read_parquet('{parquet_sql}')"
            )
        )[0]
        report["results"]["Q03_null_counts"] = q03

        # Q04: exact full-row duplicate extra rows.
        # DISTINCT is applied to every column in the normalized Parquet file.
        q04 = fetch_dicts(
            con.execute(
                f"""
                WITH total AS (
                    SELECT COUNT(*) AS total_rows
                    FROM read_parquet('{parquet_sql}')
                ),
                unique_rows AS (
                    SELECT COUNT(*) AS distinct_rows
                    FROM (
                        SELECT DISTINCT *
                        FROM read_parquet('{parquet_sql}')
                    ) AS distinct_data
                )
                SELECT total.total_rows,
                       unique_rows.distinct_rows,
                       total.total_rows - unique_rows.distinct_rows
                           AS duplicate_extra_rows
                FROM total CROSS JOIN unique_rows
                """
            )
        )[0]
        report["results"]["Q04_exact_duplicates"] = q04

        # Q04B: compare full-row uniqueness in the original source CSV.
        # This helps locate whether repeated records already exist in the source.
        q04_source = fetch_dicts(
            con.execute(
                f"""
                WITH total AS (
                    SELECT COUNT(*) AS total_source_rows
                    FROM read_csv_auto('{source_sql}', header=true, sample_size=-1)
                ),
                unique_rows AS (
                    SELECT COUNT(*) AS distinct_source_rows
                    FROM (
                        SELECT DISTINCT *
                        FROM read_csv_auto(
                            '{source_sql}', header=true, sample_size=-1
                        )
                    ) AS distinct_source_data
                )
                SELECT total.total_source_rows,
                       unique_rows.distinct_source_rows,
                       total.total_source_rows - unique_rows.distinct_source_rows
                           AS source_duplicate_extra_rows
                FROM total CROSS JOIN unique_rows
                """
            )
        )[0]
        report["results"]["Q04B_source_exact_duplicates"] = q04_source

        # Q04C: sample distinct normalized records for visual inspection.
        q04_sample = fetch_dicts(
            con.execute(
                f"""
                SELECT DISTINCT *
                FROM read_parquet('{parquet_sql}')
                LIMIT 5
                """
            )
        )
        report["results"]["Q04C_sample_distinct_normalized_rows"] = q04_sample

        # Q05: BilledCost aggregate
        q05 = fetch_dicts(
            con.execute(
                f"""
                SELECT COUNT(*) AS rows,
                       SUM(BilledCost) AS total_billed_cost,
                       MIN(BilledCost) AS minimum_billed_cost,
                       MAX(BilledCost) AS maximum_billed_cost
                FROM read_parquet('{parquet_sql}')
                """
            )
        )[0]
        report["results"]["Q05_billed_cost_aggregate"] = q05

        # Q06: totals by currency
        q06 = fetch_dicts(
            con.execute(
                f"""
                SELECT BillingCurrency, COUNT(*) AS rows,
                       SUM(BilledCost) AS total_billed_cost
                FROM read_parquet('{parquet_sql}')
                GROUP BY BillingCurrency
                ORDER BY BillingCurrency
                """
            )
        )
        report["results"]["Q06_currency_totals"] = q06

        # Q07: invalid charge-period ordering
        q07 = con.execute(
            f"""
            SELECT COUNT(*) AS invalid_charge_period_rows
            FROM read_parquet('{parquet_sql}')
            WHERE ChargePeriodStart IS NOT NULL
              AND ChargePeriodEnd IS NOT NULL
              AND ChargePeriodStart >= ChargePeriodEnd
            """
        ).fetchone()[0]
        report["results"]["Q07_invalid_charge_periods"] = {
            "invalid_charge_period_rows": q07
        }

        # Q08: source vs normalized row count and cost total
        q08 = fetch_dicts(
            con.execute(
                f"""
                WITH source AS (
                    SELECT COUNT(*) AS rows,
                           SUM(TRY_CAST(BilledCost AS DECIMAL(38,10))) AS total_cost
                    FROM read_csv_auto('{source_sql}', header=true, sample_size=-1)
                ),
                normalized AS (
                    SELECT COUNT(*) AS rows, SUM(BilledCost) AS total_cost
                    FROM read_parquet('{parquet_sql}')
                )
                SELECT
                    source.rows AS source_rows,
                    normalized.rows AS normalized_rows,
                    source.total_cost AS source_billed_cost,
                    normalized.total_cost AS normalized_billed_cost,
                    source.total_cost - normalized.total_cost AS cost_difference,
                    source.rows = normalized.rows AS row_count_match,
                    source.total_cost = normalized.total_cost AS cost_total_match
                FROM source CROSS JOIN normalized
                """
            )
        )[0]
        report["results"]["Q08_source_vs_normalized"] = q08

        # Q09: fields that must not be fabricated
        forbidden = [
            c for c in
            ("EffectiveCost", "BillingPeriodStart", "BillingPeriodEnd")
            if c in output_columns
        ]
        report["results"]["Q09_unavailable_fields"] = {
            "forbidden_fields_found": forbidden,
            "expected_absent": True,
        }

        # Overall checks: all required mapped fields must be non-null,
        # source and normalized row/cost totals must match, and every
        # full-row duplicate and invalid period check must pass.
        nulls_are_zero = all(value == 0 for value in q03.values())
        checks = {
            "row_count_match": bool(q08["row_count_match"]),
            "billed_cost_total_match": bool(q08["cost_total_match"]),
            "no_exact_duplicate_extra_rows": q04["duplicate_extra_rows"] == 0,
            "no_invalid_charge_period_rows": q07 == 0,
            "required_mapped_fields_have_no_nulls": nulls_are_zero,
            "forbidden_fields_absent": len(forbidden) == 0,
            "expected_columns_present": len(missing_columns) == 0,
        }
        report["checks"] = checks
        report["overall_pass"] = all(checks.values())

    except Exception as exc:
        report["overall_pass"] = False
        report["error"] = f"{type(exc).__name__}: {exc}"
        print(f"VALIDATION ERROR: {report['error']}", file=sys.stderr)
    finally:
        con.close()

    rendered = json.dumps(json_safe(report), indent=2, ensure_ascii=False)
    print("\n========== AZURE FOCUS VALIDATION JSON ==========")
    print(rendered)

    if not args.no_report:
        report_path = args.report.resolve()
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(rendered + "\n", encoding="utf-8")
        print(f"\nJSON report saved to: {report_path}")

    return 0 if report.get("overall_pass") else 1


if __name__ == "__main__":
    raise SystemExit(main())
