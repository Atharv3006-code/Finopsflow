"""
FinOpsFlow - Azure billing extraction, Parquet conversion, DuckDB loading,
validation, and CSV-vs-Parquet benchmark.

Uses the approved project source:
    data/raw/focus_sample_100000_data.csv

No billing records are fabricated. Azure rows are selected from the approved
FOCUS source where ProviderName == "Microsoft".
"""
from pathlib import Path
import json
import time
import pandas as pd
import duckdb

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "raw" / "focus_sample_100000_data.csv"
PROCESSED_DIR = ROOT / "data" / "processed"
PARQUET = PROCESSED_DIR / "azure_billing.parquet"
DB_PATH = ROOT / "database" / "finopsflow.duckdb"
REPORT = ROOT / "docs" / "azure_billing_report.md"
TABLE = "azure_billing"
PROVIDER_COLUMN = "ProviderName"
PROVIDER_VALUE = "Microsoft"

def qident(name: str) -> str:
    return '"' + name.replace('"', '""') + '"'

def main():
    if not SOURCE.exists():
        raise FileNotFoundError(
            f"Approved source not found: {SOURCE}\n"
            "Place focus_sample_100000_data.csv at data/raw/; do not generate "
            "replacement/fabricated billing records."
        )

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    # Read approved source and extract Microsoft/Azure provider rows.
    start = time.perf_counter()
    source_df = pd.read_csv(SOURCE, low_memory=False)
    csv_read_seconds = time.perf_counter() - start

    if PROVIDER_COLUMN not in source_df.columns:
        raise KeyError(
            f"Expected '{PROVIDER_COLUMN}' column. Available columns: "
            f"{list(source_df.columns)}"
        )

    azure_df = source_df[
        source_df[PROVIDER_COLUMN].astype("string").str.strip().str.casefold()
        == PROVIDER_VALUE.casefold()
    ].copy()

    if azure_df.empty:
        raise ValueError(
            "No Microsoft provider rows found. Check ProviderName values "
            "in the approved FOCUS source."
        )

    # Keep the extracted subset as a separate CSV and Parquet dataset.
    azure_csv = PROCESSED_DIR / "azure_billing.csv"
    azure_df.to_csv(azure_csv, index=False)
    azure_df.to_parquet(PARQUET, index=False)

    # Load only the dedicated table. Never drop or replace the shared billing table.
    con = duckdb.connect(str(DB_PATH))
    try:
        con.register("azure_df", azure_df)
        con.execute(
            f"CREATE OR REPLACE TABLE {qident(TABLE)} AS SELECT * FROM azure_df"
        )

        db_count = con.execute(
            f"SELECT COUNT(*) FROM {qident(TABLE)}"
        ).fetchone()[0]
        parquet_count = con.execute(
            "SELECT COUNT(*) FROM read_parquet(?)", [str(PARQUET)]
        ).fetchone()[0]

        # CSV vs Parquet read benchmark (same extracted Azure subset).
        t0 = time.perf_counter()
        csv_count = con.execute(
            "SELECT COUNT(*) FROM read_csv_auto(?)", [str(azure_csv)]
        ).fetchone()[0]
        csv_scan_seconds = time.perf_counter() - t0

        t0 = time.perf_counter()
        parquet_scan_count = con.execute(
            "SELECT COUNT(*) FROM read_parquet(?)", [str(PARQUET)]
        ).fetchone()[0]
        parquet_scan_seconds = time.perf_counter() - t0

        columns = [r[0] for r in con.execute(
            f"DESCRIBE {qident(TABLE)}"
        ).fetchall()]

        null_counts = {}
        for col in columns:
            null_counts[col] = con.execute(
                f"SELECT COUNT(*) FROM {qident(TABLE)} "
                f"WHERE {qident(col)} IS NULL"
            ).fetchone()[0]

        duplicate_count = con.execute(
            f"SELECT COUNT(*) FROM ("
            f"SELECT *, COUNT(*) AS n FROM {qident(TABLE)} "
            f"GROUP BY ALL HAVING COUNT(*) > 1)"
        ).fetchone()[0]

        # Discover common FOCUS cost/service fields without assuming all exist.
        cost_candidates = ["BilledCost", "EffectiveCost", "ListCost"]
        service_candidates = ["ServiceName", "ServiceCategory"]
        currency_candidates = ["BillingCurrency", "PricingCurrency"]

        cost_col = next((c for c in cost_candidates if c in columns), None)
        service_col = next((c for c in service_candidates if c in columns), None)
        currency_col = next((c for c in currency_candidates if c in columns), None)

        cost_summary = None
        if cost_col:
            cost_summary = con.execute(
                f"SELECT SUM(TRY_CAST({qident(cost_col)} AS DOUBLE)) "
                f"FROM {qident(TABLE)}"
            ).fetchone()[0]

        service_rows = []
        if service_col:
            service_rows = con.execute(
                f"SELECT CAST({qident(service_col)} AS VARCHAR), COUNT(*) "
                f"FROM {qident(TABLE)} GROUP BY 1 ORDER BY 2 DESC LIMIT 10"
            ).fetchall()

        currency_rows = []
        if currency_col:
            currency_rows = con.execute(
                f"SELECT CAST({qident(currency_col)} AS VARCHAR), COUNT(*) "
                f"FROM {qident(TABLE)} GROUP BY 1 ORDER BY 2 DESC"
            ).fetchall()

        # Persist results for reproducibility.
        results = {
            "source_file": str(SOURCE.relative_to(ROOT)),
            "extracted_provider": PROVIDER_VALUE,
            "source_rows": int(len(source_df)),
            "azure_rows": int(len(azure_df)),
            "azure_columns": int(len(columns)),
            "duckdb_rows": int(db_count),
            "parquet_rows": int(parquet_count),
            "csv_scan_rows": int(csv_count),
            "parquet_scan_rows": int(parquet_scan_count),
            "null_counts": null_counts,
            "duplicate_group_count": int(duplicate_count),
            "cost_column": cost_col,
            "cost_sum": float(cost_summary) if cost_summary is not None else None,
            "service_column": service_col,
            "top_services": service_rows,
            "currency_column": currency_col,
            "currencies": currency_rows,
            "csv_scan_seconds": csv_scan_seconds,
            "parquet_scan_seconds": parquet_scan_seconds,
            "columns": columns,
        }
        (PROCESSED_DIR / "azure_validation_results.json").write_text(
            json.dumps(results, indent=2, default=str), encoding="utf-8"
        )
        write_report(results)
    finally:
        con.close()

    print("Azure billing pipeline completed.")
    print(f"Extracted rows: {len(azure_df):,}")
    print(f"Columns: {len(azure_df.columns)}")
    print(f"Parquet: {PARQUET}")
    print(f"DuckDB table: {TABLE}")
    print(f"Report: {REPORT}")

def write_report(r):
    def fmt(v):
        return "N/A" if v is None else str(v)
    null_lines = "\n".join(
        f"| `{k}` | {v:,} |" for k, v in r["null_counts"].items()
    )
    service_lines = "\n".join(
        f"| {name} | {count:,} |" for name, count in r["top_services"]
    ) or "| Not available | N/A |"
    currency_lines = "\n".join(
        f"| {name} | {count:,} |" for name, count in r["currencies"]
    ) or "| Not available | N/A |"
    content = f"""# FinOpsFlow – Azure Billing Pipeline Report

## 1. Objective
Extract Microsoft/Azure provider records from the approved FOCUS source,
create a separate Azure CSV and Parquet dataset, load a dedicated DuckDB
table, validate the result, and compare CSV/Parquet scan performance.

## 2. Dataset provenance
- Approved source: `{r['source_file']}`
- Extraction rule: `{PROVIDER_COLUMN} = '{PROVIDER_VALUE}'`
- Data classification: extracted records from the approved project dataset;
  no synthetic or fabricated billing records were created.
- Source rows: {r['source_rows']:,}

## 3. Output artifacts
- `data/processed/azure_billing.csv`
- `data/processed/azure_billing.parquet`
- DuckDB database: `database/finopsflow.duckdb`
- Dedicated table: `{TABLE}`
- Machine-readable results: `data/processed/azure_validation_results.json`

## 4. Dataset profile
| Metric | Result |
|---|---:|
| Azure rows | {r['azure_rows']:,} |
| Columns | {r['azure_columns']:,} |
| DuckDB table rows | {r['duckdb_rows']:,} |
| Parquet rows | {r['parquet_rows']:,} |

## 5. Validation results
- Row-count consistency (CSV extraction, Parquet, DuckDB): {
    'PASS' if r['azure_rows'] == r['parquet_rows'] == r['duckdb_rows'] else 'FAIL'
}
- Duplicate full-row groups: {r['duplicate_group_count']:,}
- Cost field detected: `{r['cost_column']}`
- Sum of `{r['cost_column']}`: {fmt(r['cost_sum'])}
- Service field detected: `{r['service_column']}`
- Currency field detected: `{r['currency_column']}`

### NULL counts by column
| Column | NULL rows |
|---|---:|
{null_lines}

### Top services by record count
| Service | Rows |
|---|---:|
{service_lines}

### Currency distribution
| Currency | Rows |
|---|---:|
{currency_lines}

## 6. CSV vs Parquet benchmark
Measured using DuckDB `COUNT(*)` scans on the same extracted dataset.
| Format | Rows returned | Scan time (seconds) |
|---|---:|---:|
| CSV | {r['csv_scan_rows']:,} | {r['csv_scan_seconds']:.6f} |
| Parquet | {r['parquet_scan_rows']:,} | {r['parquet_scan_seconds']:.6f} |

Benchmark timings are environment-dependent; run again on the target machine
for comparable results. A single scan is indicative, not a comprehensive
performance study.

## 7. Execution
From the repository root:
```bash
pip install pandas pyarrow duckdb
python scripts/azure_billing_pipeline.py
```

## 8. Scope and safeguards
- The shared `billing` table is not modified.
- Only the dedicated `{TABLE}` table is created/replaced.
- The pipeline does not generate billing records.
- The approved raw source remains unchanged.
"""
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(content, encoding="utf-8")

if __name__ == "__main__":
    main()
