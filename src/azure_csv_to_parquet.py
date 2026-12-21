
"""
azure_csv_to_parquet.py
=======================
FinOpsFlow - Azure 1 Million Row Billing Dataset Pipeline

Features:
1. Read Azure billing CSV
2. Convert CSV to Parquet using Snappy compression
3. Read Parquet back and measure performance
4. Load Parquet into DuckDB as azure_billing
5. Protect existing billing table
6. Save benchmark measurements
7. Execute SQL validation queries
8. Update Azure Markdown report

Dataset: SYNTHETIC MOCK DATA
"""

import csv
import datetime as dt
import platform
import re
import sys
import time
from pathlib import Path

import duckdb
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq


# ============================================================
# 1. PROJECT PATHS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

CSV_PATH = BASE_DIR / "data" / "raw" / "azure_billing_1m.csv"

PARQUET_PATH = BASE_DIR / "data" / "parquet" / "azure_billing_1m.parquet"

SQL_PATH = BASE_DIR / "sql" / "azure_large_dataset_validation.sql"

BENCHMARK_PATH = BASE_DIR / "results" / "azure_parquet_benchmark.csv"

REPORT_PATH = BASE_DIR / "docs" / "azure_billing_report.md"

DUCKDB_PATH = BASE_DIR / "database" / "finopsflow.duckdb"


# ============================================================
# 2. CONFIGURATION
# ============================================================

TABLE_NAME = "azure_billing"
EXISTING_TABLE = "billing"

COMPRESSION = "snappy"

DATASET_NAME = "azure_billing_1m"

EXPECTED_ROWS = 1_000_000

MB = 1024 * 1024


# ============================================================
# 3. UTILITY FUNCTIONS
# ============================================================

def size_mb(path: Path) -> float:
    """Return file size in MB."""
    return path.stat().st_size / MB


def markdown_table(columns, rows) -> str:
    """Convert SQL query results into a Markdown table."""

    lines = [
        "| " + " | ".join(columns) + " |",
        "|" + "|".join(["---"] * len(columns)) + "|"
    ]

    for row in rows:
        values = [
            str(value) if value is not None else "NULL"
            for value in row
        ]

        lines.append("| " + " | ".join(values) + " |")

    return "\n".join(lines)


def replace_block(report: str, name: str, content: str) -> str:
    """Replace content between report markers."""

    pattern = re.compile(
        rf"(<!-- BEGIN:{re.escape(name)} -->)"
        rf"(.*?)"
        rf"(<!-- END:{re.escape(name)} -->)",
        re.DOTALL
    )

    if not pattern.search(report):
        heading = name.replace("_", " ").title()
        return (
            f"{report.rstrip()}\n\n"
            f"### {heading}\n\n"
            f"<!-- BEGIN:{name} -->\n"
            f"{content}\n"
            f"<!-- END:{name} -->\n"
        )

    return pattern.sub(
        lambda match: (
            f"{match.group(1)}\n"
            f"{content}\n"
            f"{match.group(3)}"
        ),
        report
    )


# ============================================================
# 4. SQL VALIDATION FUNCTION
# ============================================================

def run_sql_file(con) -> str:
    """
    Execute SQL validation queries.

    SQL blocks must follow this format:

    -- [Q01] Row Count
    SELECT COUNT(*) FROM azure_billing;
    """

    if not SQL_PATH.exists():
        raise FileNotFoundError(
            f"\nSQL validation file not found:\n{SQL_PATH}\n\n"
            "Please check that the file exists inside the sql folder."
        )

    text = SQL_PATH.read_text(encoding="utf-8")
    text = text.replace(
        "__CSV_PATH__",
        str(CSV_PATH).replace("\\", "/").replace("'", "''")
    )
    text = text.replace(
        "__PARQUET_PATH__",
        str(PARQUET_PATH).replace("\\", "/").replace("'", "''")
    )

    blocks = re.split(
        r"^-- \[(Q\d+)\] (.*)$",
        text,
        flags=re.MULTILINE
    )

    if len(blocks) < 4:
        raise ValueError(
            "No valid SQL query blocks found. "
            "Use the format: -- [Q01] Query Title"
        )

    parts = []

    for i in range(1, len(blocks), 3):

        qid = blocks[i]
        title = blocks[i + 1].strip()
        body = blocks[i + 2]

        # Remove SQL comments and blank lines.
        statement = "\n".join(
            line
            for line in body.splitlines()
            if not line.strip().startswith("--")
        ).strip()

        statement = statement.rstrip(";").strip()

        if not statement:
            print(f"Skipping empty query: {qid}")
            continue

        print(f"Executing {qid}: {title}")

        cursor = con.execute(statement)

        columns = [
            description[0]
            for description in cursor.description
        ]

        rows = cursor.fetchall()

        if "validation_status" in columns:
            status_index = columns.index("validation_status")
            statuses = [str(row[status_index]).upper() for row in rows]
            if not statuses or any(status != "PASS" for status in statuses):
                raise RuntimeError(
                    f"{qid} failed: CSV and Parquet billing totals do not match."
                )

        print(
            f"  {qid} {title}: {len(rows)} row(s)"
        )

        parts.append(
            f"#### {qid} - {title}\n\n"
            f"{markdown_table(columns, rows)}\n"
        )

    return "\n".join(parts)


# ============================================================
# 5. MAIN PIPELINE
# ============================================================

def main():

    print("=" * 65)
    print("FINOPSFLOW - AZURE BILLING DATA PIPELINE")
    print("=" * 65)

    # --------------------------------------------------------
    # Validate input files
    # --------------------------------------------------------

    if not CSV_PATH.exists():
        sys.exit(
            f"CSV file not found: {CSV_PATH}\n"
            "Run: python src/generate_azure_mock_data.py"
        )

    if not SQL_PATH.exists():
        sys.exit(
            f"SQL file not found: {SQL_PATH}\n"
            "Check sql/azure_large_dataset_validation.sql"
        )

    # Create required output directories.

    PARQUET_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    BENCHMARK_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    REPORT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # --------------------------------------------------------
    # STEP 1: Read CSV
    # --------------------------------------------------------

    print("\nSTEP 1: Reading CSV")

    start = time.perf_counter()

    df = pd.read_csv(
        CSV_PATH,
        parse_dates=[
            "ChargePeriodStart",
            "ChargePeriodEnd"
        ]
    )

    csv_read_time = time.perf_counter() - start

    csv_rows = len(df)

    print(
        f"CSV read: {csv_rows:,} rows "
        f"in {csv_read_time:.2f} seconds"
    )

    if csv_rows != EXPECTED_ROWS:
        raise ValueError(
            f"Expected {EXPECTED_ROWS:,} rows, "
            f"but found {csv_rows:,}"
        )

    # --------------------------------------------------------
    # STEP 2: Convert CSV to Parquet
    # --------------------------------------------------------

    print("\nSTEP 2: Converting CSV to Parquet")

    start = time.perf_counter()

    arrow_table = pa.Table.from_pandas(
        df,
        preserve_index=False
    )

    pq.write_table(
        arrow_table,
        PARQUET_PATH,
        compression=COMPRESSION
    )

    parquet_write_time = time.perf_counter() - start

    parquet_size = size_mb(PARQUET_PATH)

    print(
        f"Parquet write: {parquet_write_time:.2f} seconds"
    )

    print(
        f"Parquet size: {parquet_size:.2f} MB"
    )

    # --------------------------------------------------------
    # STEP 3: Read Parquet
    # --------------------------------------------------------

    print("\nSTEP 3: Reading Parquet")

    start = time.perf_counter()

    back = pq.read_table(PARQUET_PATH)

    parquet_read_time = time.perf_counter() - start

    parquet_rows = back.num_rows

    print(
        f"Parquet read: {parquet_rows:,} rows "
        f"in {parquet_read_time:.2f} seconds"
    )

    if parquet_rows != EXPECTED_ROWS:
        raise ValueError(
            "Parquet row count does not match expected count"
        )

    del df, arrow_table, back

    # --------------------------------------------------------
    # STEP 4: Load into DuckDB
    # --------------------------------------------------------

    print("\nSTEP 4: Loading data into DuckDB")

    con = duckdb.connect(str(DUCKDB_PATH))

    try:

        existing_tables = {
            row[0]
            for row in con.execute(
                "SHOW TABLES"
            ).fetchall()
        }

        before = None

        if EXISTING_TABLE in existing_tables:

            before = con.execute(
                f"SELECT COUNT(*) FROM {EXISTING_TABLE}"
            ).fetchone()[0]

        # Create or replace only the Azure-specific table.

        con.execute(
            f"""
            CREATE OR REPLACE TABLE {TABLE_NAME}
            AS
            SELECT *
            FROM read_parquet(?)
            """,
            [str(PARQUET_PATH)]
        )

        duckdb_rows = con.execute(
            f"SELECT COUNT(*) FROM {TABLE_NAME}"
        ).fetchone()[0]

        print(
            f"DuckDB table: {TABLE_NAME} "
            f"has {duckdb_rows:,} rows"
        )

        if duckdb_rows != EXPECTED_ROWS:
            raise ValueError(
                "DuckDB row count validation failed"
            )

        # Verify existing billing table is unchanged.

        if before is not None:

            after = con.execute(
                f"SELECT COUNT(*) FROM {EXISTING_TABLE}"
            ).fetchone()[0]

            if before != after:
                raise AssertionError(
                    "Existing billing table changed!"
                )

            print(
                f"Existing billing table protected: "
                f"{after:,} rows"
            )

        else:

            print(
                "No existing billing table found. "
                "Nothing to protect."
            )

        # ----------------------------------------------------
        # STEP 5: Save benchmark
        # ----------------------------------------------------

        print("\nSTEP 5: Saving benchmark results")

        result = {
            "dataset_name": DATASET_NAME,
            "number_of_rows": duckdb_rows,
            "csv_size_mb": round(
                size_mb(CSV_PATH), 2
            ),
            "parquet_size_mb": round(
                parquet_size, 2
            ),
            "csv_read_time_sec": round(
                csv_read_time, 3
            ),
            "parquet_write_time_sec": round(
                parquet_write_time, 3
            ),
            "parquet_read_time_sec": round(
                parquet_read_time, 3
            ),
            "duckdb_loaded_row_count": duckdb_rows,
            "compression_type": COMPRESSION
        }

        with open(
            BENCHMARK_PATH,
            "w",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=list(result.keys())
            )

            writer.writeheader()
            writer.writerow(result)

        print(
            f"Benchmark saved: {BENCHMARK_PATH}"
        )

        # ----------------------------------------------------
        # STEP 6: Execute SQL validation
        # ----------------------------------------------------

        print("\nSTEP 6: Running SQL validation queries")

        sql_markdown = run_sql_file(con)

        print(
            "\nAll SQL validation queries executed."
        )

    finally:

        con.close()

    # --------------------------------------------------------
    # STEP 7: Update Markdown report
    # --------------------------------------------------------

    print("\nSTEP 7: Updating Azure report")

    if not REPORT_PATH.exists():

        print(
            f"WARNING: Report template not found: "
            f"{REPORT_PATH}"
        )

        print(
            "Create the report template with "
            "BENCHMARK, SQL_RESULTS and RUN_INFO markers."
        )

        print("\nPipeline completed, but report was not updated.")
        return

    csv_size = size_mb(CSV_PATH)

    ratio = (
        csv_size / parquet_size
        if parquet_size else 0
    )

    speedup = (
        csv_read_time / parquet_read_time
        if parquet_read_time else 0
    )

    benchmark_markdown = markdown_table(
        ["Metric", "Value"],
        [
            ("Dataset name", DATASET_NAME),
            ("Number of rows", f"{duckdb_rows:,}"),
            ("CSV file size (MB)", round(csv_size, 2)),
            ("Parquet file size (MB)", round(parquet_size, 2)),
            ("CSV read time (s)", round(csv_read_time, 3)),
            ("Parquet write time (s)", round(parquet_write_time, 3)),
            ("Parquet read time (s)", round(parquet_read_time, 3)),
            ("DuckDB loaded row count", f"{duckdb_rows:,}"),
            ("Compression type", COMPRESSION),
            ("CSV / Parquet size ratio", f"{ratio:.2f}x"),
            ("CSV read / Parquet read time ratio", f"{speedup:.2f}x")
        ]
    )

    run_info = (
        f"- Executed on: "
        f"{dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        f"- Python {platform.python_version()}, "
        f"pandas {pd.__version__}, "
        f"PyArrow {pa.__version__}, "
        f"DuckDB {duckdb.__version__}\n"
        f"- Platform: {platform.platform()}"
    )

    report = REPORT_PATH.read_text(
        encoding="utf-8"
    )

    report = replace_block(
        report,
        "BENCHMARK",
        benchmark_markdown
    )

    report = replace_block(
        report,
        "SQL_RESULTS",
        sql_markdown
    )

    report = replace_block(
        report,
        "RUN_INFO",
        run_info
    )

    REPORT_PATH.write_text(
        report,
        encoding="utf-8"
    )

    print(
        f"Report updated: {REPORT_PATH}"
    )

    # --------------------------------------------------------
    # FINAL SUMMARY
    # --------------------------------------------------------

    print("\n" + "=" * 65)
    print("AZURE BILLING PIPELINE COMPLETED SUCCESSFULLY")
    print("=" * 65)

    print(f"CSV rows       : {csv_rows:,}")
    print(f"Parquet rows   : {parquet_rows:,}")
    print(f"DuckDB rows    : {duckdb_rows:,}")

    print(f"CSV read       : {csv_read_time:.2f} sec")
    print(f"Parquet write  : {parquet_write_time:.2f} sec")
    print(f"Parquet read   : {parquet_read_time:.2f} sec")

    print(f"Parquet size   : {parquet_size:.2f} MB")

    print("\nGenerated deliverables:")
    print(f"1. {PARQUET_PATH}")
    print(f"2. {BENCHMARK_PATH}")
    print(f"3. {REPORT_PATH}")

    print("\nDone!")


# ============================================================
# 8. ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()
