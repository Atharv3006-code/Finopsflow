"""
Conservative Azure billing -> FOCUS 1.0 field mapping.

- Reads the existing source CSV without modifying it.
- Writes a normalized Parquet file.
- Uses an in-memory DuckDB connection; does not touch the shared project DB.
- Does not infer EffectiveCost, BillingPeriodStart, or BillingPeriodEnd.
- Validates exact duplicates and preservation of source-level distinctions.
- Writes a validation JSON report with measured results.
"""
from pathlib import Path
import argparse
import json
from datetime import datetime, timezone

import duckdb


SOURCE_COLUMNS = [
    "BillingAccountId", "SubAccountId", "ProviderName", "ServiceName",
    "ResourceId", "Region", "UsageQuantity", "UsageUnit",
    "BillingCurrency", "BilledCost", "ChargePeriodStart", "ChargePeriodEnd",
]

EXPECTED_OUTPUT_COLUMNS = [
    "BillingAccountId", "SubAccountId", "ProviderName", "ServiceName",
    "ResourceId", "RegionName", "ConsumedQuantity", "ConsumedUnit",
    "BillingCurrency", "BilledCost", "ChargePeriodStart", "ChargePeriodEnd",
]

# Direct semantic mappings only. Region is treated as a human-readable name,
# not RegionId, because the source does not establish a canonical region ID.
MAPPING_SQL = """
SELECT
    CAST(BillingAccountId AS VARCHAR) AS BillingAccountId,
    CAST(SubAccountId AS VARCHAR) AS SubAccountId,
    CAST(ProviderName AS VARCHAR) AS ProviderName,
    CAST(ServiceName AS VARCHAR) AS ServiceName,
    CAST(ResourceId AS VARCHAR) AS ResourceId,
    CAST(Region AS VARCHAR) AS RegionName,
    TRY_CAST(UsageQuantity AS DECIMAL(38, 10)) AS ConsumedQuantity,
    CAST(UsageUnit AS VARCHAR) AS ConsumedUnit,
    CAST(BillingCurrency AS VARCHAR) AS BillingCurrency,
    TRY_CAST(BilledCost AS DECIMAL(38, 10)) AS BilledCost,
    TRY_CAST(ChargePeriodStart AS TIMESTAMP) AS ChargePeriodStart,
    TRY_CAST(ChargePeriodEnd AS TIMESTAMP) AS ChargePeriodEnd
FROM azure_source
"""

MAPPED_FIELDS = [
    "BillingAccountId", "SubAccountId", "ProviderName", "ServiceName",
    "ResourceId", "RegionName", "ConsumedQuantity", "ConsumedUnit",
    "BillingCurrency", "BilledCost", "ChargePeriodStart", "ChargePeriodEnd",
]


def duplicate_extra_rows(con, relation_sql):
    """Count exact duplicate extras across every column in a relation."""
    total_rows = con.execute(
        f"SELECT COUNT(*) FROM {relation_sql}"
    ).fetchone()[0]
    distinct_rows = con.execute(
        f"SELECT COUNT(*) FROM (SELECT DISTINCT * FROM {relation_sql}) AS d"
    ).fetchone()[0]
    return total_rows - distinct_rows, total_rows, distinct_rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/raw/azure_billing_1m.csv")
    parser.add_argument("--output", default="data/processed/azure_focus_normalized.parquet")
    parser.add_argument("--report", default="docs/azure_focus_validation_results.json")
    args = parser.parse_args()

    root = Path(__file__).resolve().parents[1]
    source = (root / args.input).resolve()
    output = (root / args.output).resolve()
    report_path = (root / args.report).resolve()

    if not source.is_file():
        raise FileNotFoundError(f"Azure source CSV not found: {source}")
    output.parent.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)

    con = duckdb.connect(database=":memory:")
    try:
        source_sql_path = str(source).replace("\\\\", "/").replace("'", "''")
        output_sql_path = str(output).replace("\\\\", "/").replace("'", "''")

        con.execute(f"""
            CREATE TEMP VIEW azure_source AS
            SELECT * FROM read_csv_auto('{source_sql_path}', header=true, sample_size=-1)
        """)

        source_columns = [r[0] for r in con.execute(
            "DESCRIBE SELECT * FROM azure_source"
        ).fetchall()]
        missing = [c for c in SOURCE_COLUMNS if c not in source_columns]
        if missing:
            raise ValueError(f"Required source columns are missing: {missing}")

        source_rows = con.execute("SELECT COUNT(*) FROM azure_source").fetchone()[0]
        source_cost = con.execute("""
            SELECT SUM(TRY_CAST(BilledCost AS DECIMAL(38,10)))
            FROM azure_source
        """).fetchone()[0]
        source_currency_counts = con.execute("""
            SELECT BillingCurrency, COUNT(*)
            FROM azure_source GROUP BY BillingCurrency ORDER BY BillingCurrency
        """).fetchall()

        # Count exact duplicate source rows independently from normalized rows.
        source_duplicate_rows, source_rows_checked, source_distinct_rows = (
            duplicate_extra_rows(con, "azure_source")
        )

        # Materialize the mapped records once so the same rows are written to
        # Parquet and used for validation.
        con.execute(
            "CREATE TEMP TABLE azure_focus_normalized AS " + MAPPING_SQL
        )
        normalized_rows = con.execute(
            "SELECT COUNT(*) FROM azure_focus_normalized"
        ).fetchone()[0]
        normalized_cost = con.execute("""
            SELECT SUM(BilledCost) FROM azure_focus_normalized
        """).fetchone()[0]

        duplicate_rows, normalized_rows_checked, normalized_distinct_rows = (
            duplicate_extra_rows(con, "azure_focus_normalized")
        )

        # Verify that the mapping did not collapse distinct source records.
        # This compares source-row uniqueness with uniqueness after the
        # documented field casts/renames, rather than comparing aggregate totals.
        mapped_distinct_rows = con.execute("""
            SELECT COUNT(*) FROM (
                SELECT DISTINCT * FROM azure_focus_normalized
            ) AS mapped_distinct
        """).fetchone()[0]
        source_distinction_loss_rows = source_distinct_rows - mapped_distinct_rows

        null_counts = {}
        for col in MAPPED_FIELDS:
            null_counts[col] = con.execute(
                f'SELECT COUNT(*) FROM azure_focus_normalized WHERE "{col}" IS NULL'
            ).fetchone()[0]

        invalid_periods = con.execute("""
            SELECT COUNT(*) FROM azure_focus_normalized
            WHERE ChargePeriodStart IS NOT NULL
              AND ChargePeriodEnd IS NOT NULL
              AND ChargePeriodStart >= ChargePeriodEnd
        """).fetchone()[0]

        cost_difference = None
        if source_cost is not None and normalized_cost is not None:
            cost_difference = str(source_cost - normalized_cost)

        con.execute(f"""
            COPY azure_focus_normalized TO '{output_sql_path}'
            (FORMAT PARQUET, COMPRESSION ZSTD)
        """)

        parquet_relation = f"read_parquet('{output_sql_path}')"
        parquet_rows = con.execute(
            f"SELECT COUNT(*) FROM {parquet_relation}"
        ).fetchone()[0]
        parquet_cost = con.execute(
            f"SELECT SUM(BilledCost) FROM {parquet_relation}"
        ).fetchone()[0]
        parquet_duplicate_rows, parquet_rows_checked, parquet_distinct_rows = (
            duplicate_extra_rows(con, parquet_relation)
        )

        # EXCEPT ALL compares every mapped field and preserves multiplicity.
        # Both directions must be empty for exact source-mapped/Parquet equality.
        source_only_rows = con.execute(f"""
            SELECT COUNT(*) FROM (
                SELECT * FROM azure_focus_normalized
                EXCEPT ALL
                SELECT * FROM {parquet_relation}
            ) AS source_only
        """).fetchone()[0]
        parquet_only_rows = con.execute(f"""
            SELECT COUNT(*) FROM (
                SELECT * FROM {parquet_relation}
                EXCEPT ALL
                SELECT * FROM azure_focus_normalized
            ) AS parquet_only
        """).fetchone()[0]

        parquet_columns = [r[0] for r in con.execute(
            f"DESCRIBE SELECT * FROM {parquet_relation}"
        ).fetchall()]
        forbidden_fields = [
            c for c in ("EffectiveCost", "BillingPeriodStart", "BillingPeriodEnd")
            if c in parquet_columns
        ]
        nulls_are_zero = all(value == 0 for value in null_counts.values())

        checks = {
            "source_vs_normalized_row_count": source_rows == normalized_rows,
            "normalized_vs_parquet_row_count": normalized_rows == parquet_rows,
            "source_vs_normalized_billed_cost_total": (
                source_cost is not None and normalized_cost is not None
                and source_cost == normalized_cost
            ),
            "normalized_vs_parquet_billed_cost_total": normalized_cost == parquet_cost,
            "no_exact_duplicate_extra_rows": duplicate_rows == 0,
            "no_parquet_exact_duplicate_extra_rows": parquet_duplicate_rows == 0,
            "source_distinctions_preserved": (
                source_distinction_loss_rows == 0
                and source_only_rows == 0
                and parquet_only_rows == 0
            ),
            "required_mapped_fields_have_no_nulls": nulls_are_zero,
            "no_invalid_charge_period_rows": invalid_periods == 0,
            "expected_output_columns_present": (
                parquet_columns == EXPECTED_OUTPUT_COLUMNS
            ),
            "forbidden_fields_absent": len(forbidden_fields) == 0,
        }

        result = {
            "executed_at_utc": datetime.now(timezone.utc).isoformat(),
            "source_file": str(source),
            "output_file": str(output),
            "database_mode": "in-memory (shared database untouched)",
            "source_rows": source_rows,
            "normalized_rows": normalized_rows,
            "parquet_rows": parquet_rows,
            "source_billed_cost_total": str(source_cost),
            "normalized_billed_cost_total": str(normalized_cost),
            "parquet_billed_cost_total": str(parquet_cost),
            "source_minus_normalized_cost": cost_difference,
            "source_billing_currency_counts": [
                {"BillingCurrency": str(currency), "rows": count}
                for currency, count in source_currency_counts
            ],
            "duplicate_validation": {
                "source_total_rows": source_rows_checked,
                "source_distinct_rows": source_distinct_rows,
                "source_duplicate_extra_rows": source_duplicate_rows,
                "normalized_total_rows": normalized_rows_checked,
                "normalized_distinct_rows": normalized_distinct_rows,
                "normalized_duplicate_extra_rows": duplicate_rows,
                "parquet_total_rows": parquet_rows_checked,
                "parquet_distinct_rows": parquet_distinct_rows,
                "parquet_duplicate_extra_rows": parquet_duplicate_rows,
            },
            "source_distinction_validation": {
                "source_distinct_rows_before_mapping": source_distinct_rows,
                "distinct_rows_after_mapping": mapped_distinct_rows,
                "source_distinction_loss_rows": source_distinction_loss_rows,
                "source_mapped_rows_missing_from_parquet": source_only_rows,
                "parquet_rows_not_found_in_source_mapping": parquet_only_rows,
                "comparison_method": "EXCEPT ALL across every mapped output column",
            },
            "normalized_null_counts": null_counts,
            "invalid_charge_period_rows": invalid_periods,
            "output_columns": parquet_columns,
            "forbidden_fields_found": forbidden_fields,
            "checks": checks,
            "overall_pass": all(checks.values()),
            "notes": [
                "EffectiveCost is not emitted because the source does not provide it.",
                "BillingPeriodStart and BillingPeriodEnd are not emitted because the source does not provide them.",
                "Region is mapped to RegionName, not RegionId; no canonical region identifier is available.",
                "Source-level distinction validation compares every mapped field and row multiplicity.",
                "A passing technical validation does not by itself certify complete FOCUS 1.0 conformance.",
            ],
        }
        report_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
        print("========== AZURE FOCUS NORMALIZATION VALIDATION ==========")
        print(json.dumps(result, indent=2))
        print(f"FINAL VALIDATION STATUS: {'PASS' if result['overall_pass'] else 'FAIL'}")
        if not result["overall_pass"]:
            raise SystemExit("One or more validation checks failed. Review the JSON report.")
    finally:
        con.close()


if __name__ == "__main__":
    main()
