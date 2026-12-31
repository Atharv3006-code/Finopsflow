"""
Conservative Azure billing -> FOCUS 1.0 field mapping.

- Reads the existing source CSV without modifying it.
- Writes a normalized Parquet file.
- Uses an in-memory DuckDB connection; does not touch the shared project DB.
- Does not infer EffectiveCost, BillingPeriodStart, or BillingPeriodEnd.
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
        source_sql_path = str(source).replace("\\", "/").replace("'", "''")
        output_sql_path = str(output).replace("\\", "/").replace("'", "''")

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

        con.execute("CREATE TEMP TABLE azure_focus_normalized AS " + MAPPING_SQL)
        normalized_rows = con.execute(
            "SELECT COUNT(*) FROM azure_focus_normalized"
        ).fetchone()[0]
        normalized_cost = con.execute("""
            SELECT SUM(BilledCost) FROM azure_focus_normalized
        """).fetchone()[0]

        # Count exact duplicate rows in the normalized output.
        duplicate_rows = con.execute("""
            SELECT COALESCE(SUM(n - 1), 0)
            FROM (
                SELECT COUNT(*) AS n
                FROM azure_focus_normalized
                GROUP BY ALL
                HAVING COUNT(*) > 1
            )
        """).fetchone()[0]

        null_counts = {}
        for col in [
            "BillingAccountId", "SubAccountId", "ProviderName", "ServiceName",
            "ResourceId", "RegionName", "ConsumedQuantity", "ConsumedUnit",
            "BillingCurrency", "BilledCost", "ChargePeriodStart", "ChargePeriodEnd",
        ]:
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
        parquet_rows = con.execute(
            "SELECT COUNT(*) FROM read_parquet(?)", [str(output)]
        ).fetchone()[0]
        parquet_cost = con.execute(
            "SELECT SUM(BilledCost) FROM read_parquet(?)", [str(output)]
        ).fetchone()[0]

        checks = {
            "source_vs_normalized_row_count": source_rows == normalized_rows,
            "normalized_vs_parquet_row_count": normalized_rows == parquet_rows,
            "source_vs_normalized_billed_cost_total": (
                source_cost is not None and normalized_cost is not None
                and source_cost == normalized_cost
            ),
            "normalized_vs_parquet_billed_cost_total": normalized_cost == parquet_cost,
            "invalid_charge_periods": invalid_periods == 0,
        }

        result = {
            "executed_at_utc": datetime.now(timezone.utc).isoformat(),
            "source_file": str(source),
            "output_file": str(output),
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
            "normalized_null_counts": null_counts,
            "exact_duplicate_extra_rows": duplicate_rows,
            "invalid_charge_period_rows": invalid_periods,
            "checks": checks,
            "overall_pass": all(checks.values()),
            "notes": [
                "EffectiveCost is not emitted because the source does not provide it.",
                "BillingPeriodStart and BillingPeriodEnd are not emitted because the source does not provide them.",
                "Region is mapped to RegionName, not RegionId; no canonical region identifier is available.",
                "Null counts are reported, not automatically treated as failures.",
                "A passing technical validation does not by itself certify complete FOCUS 1.0 conformance.",
            ],
        }
        report_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(json.dumps(result, indent=2))
        if not result["overall_pass"]:
            raise SystemExit("One or more validation checks failed. Review the JSON report.")
    finally:
        con.close()

if __name__ == "__main__":
    main()
