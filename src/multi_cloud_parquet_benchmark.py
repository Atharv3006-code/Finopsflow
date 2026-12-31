
from pathlib import Path
import csv
import json
import os
import platform
import sys
import time

import duckdb
import numpy as np
import pandas as pd
from pandas.testing import assert_frame_equal


# --------------------------------------------------
# PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

RESULTS_DIR = PROJECT_ROOT / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE = RESULTS_DIR / "multi_cloud_benchmark_results.csv"
SUMMARY_FILE = RESULTS_DIR / "multi_cloud_validation_summary.json"

MIN_ROWS = 1_000_000
WARMUP_RUNS = 1
REPETITIONS = 5
COMPRESSION = "ZSTD"


# --------------------------------------------------
# DATASET CONFIGURATION
# --------------------------------------------------

DATASETS = {
    "Azure": {
        "csv": PROJECT_ROOT / "data/azure/generated_azure_billing_1m.csv",
        "parquet": PROJECT_ROOT / "data/azure/generated_azure_billing_1m.parquet",
        "account": "BillingAccountId",
        "service": "ServiceName",
        "region": "Region",
        "date": "ChargePeriodStart",
        "cost": "BilledCost",
        "rebuild_parquet": True,
    },

    "AWS": {
        "csv": PROJECT_ROOT / "data/aws/aws_cur_mock.csv",
        "parquet": PROJECT_ROOT / "data/aws/aws_cur_mock.parquet",
        "account": "lineItem/UsageAccountId",
        "service": "lineItem/ProductCode",
        "region": "product/region",
        "date": "bill/BillingPeriodStartDate",
        "cost": "lineItem/UnblendedCost",
        "rebuild_parquet": True,
    },
}


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def quote_identifier(identifier):
    """Safely quote SQL column names."""
    return '"' + identifier.replace('"', '""') + '"'


def sql_path(path):
    """Prepare a file path for DuckDB SQL."""
    return "'" + str(path).replace("\\", "/").replace("'", "''") + "'"


def get_environment():
    """Collect benchmark environment information."""

    return {
        "Operating_System": platform.platform(),
        "Python": sys.version.split()[0],
        "DuckDB": duckdb.__version__,
        "Pandas": pd.__version__,
        "NumPy": np.__version__,
        "Processor": platform.processor(),
        "Logical_CPU_Count": os.cpu_count(),
        "Parquet_Compression": COMPRESSION,
    }


def validate_schema(connection, source, config):
    """Validate required dataset columns."""

    description = connection.execute(
        f"DESCRIBE SELECT * FROM {source}"
    ).fetchall()

    available_columns = {row[0] for row in description}

    required_columns = {
        config["account"],
        config["service"],
        config["region"],
        config["date"],
        config["cost"],
    }

    missing_columns = required_columns - available_columns

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {sorted(missing_columns)}"
        )

    print("Schema validation: PASS")


def get_summary(connection, source, cost_column):
    """Get row count and total billing cost."""

    cost = quote_identifier(cost_column)

    query = f"""
        SELECT
            COUNT(*) AS row_count,
            COALESCE(SUM(TRY_CAST({cost} AS DOUBLE)), 0)
                AS total_cost
        FROM {source}
    """

    result = connection.execute(query).fetchone()

    return int(result[0]), float(result[1])


def compare_summaries(csv_summary, parquet_summary):
    """Compare CSV and Parquet row counts and costs."""

    if csv_summary[0] != parquet_summary[0]:
        raise ValueError(
            "CSV and Parquet row counts do not match."
        )

    if not np.isclose(
        csv_summary[1],
        parquet_summary[1],
        rtol=1e-9,
        atol=1e-8,
    ):
        raise ValueError(
            "CSV and Parquet total billing costs do not match."
        )

    print("Row count comparison: PASS")
    print("Total billing cost comparison: PASS")


def run_query(connection, sql):
    """Execute a query and return a DataFrame."""

    return connection.execute(sql).fetchdf()


def build_queries(config):
    """Create four analytical queries."""

    account = quote_identifier(config["account"])
    service = quote_identifier(config["service"])
    region = quote_identifier(config["region"])
    date = quote_identifier(config["date"])
    cost = quote_identifier(config["cost"])

    return {
        "Service-wise Cost": f"""
            SELECT
                {service} AS category,
                SUM(TRY_CAST({cost} AS DOUBLE)) AS total_cost
            FROM {{source}}
            GROUP BY 1
            ORDER BY 1
        """,

        "Account-wise Cost": f"""
            SELECT
                {account} AS category,
                SUM(TRY_CAST({cost} AS DOUBLE)) AS total_cost
            FROM {{source}}
            GROUP BY 1
            ORDER BY 1
        """,

        "Region-wise Cost": f"""
            SELECT
                {region} AS category,
                SUM(TRY_CAST({cost} AS DOUBLE)) AS total_cost
            FROM {{source}}
            GROUP BY 1
            ORDER BY 1
        """,

        "Monthly Cost": f"""
            SELECT
                STRFTIME(
                    TRY_CAST({date} AS TIMESTAMP),
                    '%Y-%m'
                ) AS category,
                SUM(TRY_CAST({cost} AS DOUBLE)) AS total_cost
            FROM {{source}}
            GROUP BY 1
            ORDER BY 1
        """,
    }


def benchmark_query(connection, sql):
    """Run warm-up and measured repetitions."""

    for _ in range(WARMUP_RUNS):
        run_query(connection, sql)

    execution_times = []
    final_result = None

    for _ in range(REPETITIONS):
        start = time.perf_counter()

        final_result = run_query(connection, sql)

        execution_times.append(
            time.perf_counter() - start
        )

    average_time = sum(execution_times) / len(execution_times)

    return final_result, average_time


# --------------------------------------------------
# DATASET PROCESSING
# --------------------------------------------------

def process_dataset(connection, name, config, environment):

    print(f"\n--- {name} Benchmark ---")

    csv_file = config["csv"]
    parquet_file = config["parquet"]

    if not csv_file.exists():
        raise FileNotFoundError(
            f"Missing CSV file: {csv_file}"
        )

    conversion_time = 0.0

    csv_source = f"read_csv_auto({sql_path(csv_file)})"

        # Generate fresh Parquet files from the source CSV for both datasets.

    if config.get("rebuild_parquet", False):

        parquet_file.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        temp_parquet_file = parquet_file.with_name(
            parquet_file.stem + ".fresh" + parquet_file.suffix
        )

        print("Converting CSV to fresh Parquet...")

        start = time.perf_counter()

        connection.execute(
            f"""
            COPY (
                SELECT * FROM {csv_source}
            )
            TO {sql_path(temp_parquet_file)}
            (FORMAT PARQUET, COMPRESSION '{COMPRESSION}')
            """
        )

        temp_parquet_file.replace(parquet_file)

        conversion_time = time.perf_counter() - start

        print(
            f"Conversion time: {conversion_time:.4f} seconds"
        )

    if not parquet_file.exists():
        raise FileNotFoundError(
            f"Missing Parquet file: {parquet_file}"
        )

    parquet_source = (
        f"read_parquet({sql_path(parquet_file)})"
    )

    # Validate both schemas after conversion.

    print("\nValidating schemas...")

    validate_schema(connection, csv_source, config)
    validate_schema(connection, parquet_source, config)

    # Validate row counts and total costs.

    print("\nValidating row counts and total costs...")

    csv_summary = get_summary(
        connection,
        csv_source,
        config["cost"]
    )

    parquet_summary = get_summary(
        connection,
        parquet_source,
        config["cost"]
    )

    compare_summaries(csv_summary, parquet_summary)

    row_count, total_cost = csv_summary

    if row_count < MIN_ROWS:
        raise ValueError(
            f"{name}: Expected at least {MIN_ROWS:,} rows. "
            f"Found {row_count:,}."
        )

    print(f"CSV rows: {csv_summary[0]:,}")
    print(f"Parquet rows: {parquet_summary[0]:,}")
    print(f"CSV total cost: {csv_summary[1]:.8f}")
    print(f"Parquet total cost: {parquet_summary[1]:.8f}")
    print("Minimum row validation: PASS")

    # Calculate storage reduction.

    csv_size = csv_file.stat().st_size
    parquet_size = parquet_file.stat().st_size

    reduction = (
        1 - parquet_size / csv_size
    ) * 100

    # Benchmark analytical queries.

    queries = build_queries(config)
    results = []

    print("\nStarting query benchmarks...")

    for query_name, query_template in queries.items():

        format_results = {}

        for format_name, source in [
            ("CSV", csv_source),
            ("Parquet", parquet_source),
        ]:

            sql = query_template.format(
                source=source
            )

            frame, average_time = benchmark_query(
                connection,
                sql
            )

            format_results[format_name] = frame

            results.append({
                "Dataset": name,
                "Query": query_name,
                "Format": format_name,
                "Warmup_Runs": WARMUP_RUNS,
                "Measured_Repetitions": REPETITIONS,
                "Average_Time_Seconds": average_time,
                "Conversion_Time_Seconds": conversion_time,
                "CSV_Size_MB": csv_size / (1024 ** 2),
                "Parquet_Size_MB": parquet_size / (1024 ** 2),
                "Storage_Reduction_Percent": reduction,
                "Result_Match": "",
                "Row_Count_Match": "PASS",
                "Total_Cost_Match": "PASS",
                "Benchmark_Status": "PASS",
            })

            print(
                f"{query_name} | {format_name}: "
                f"{average_time:.6f} seconds"
            )

        # Compare CSV and Parquet query results.

        try:

            assert_frame_equal(
                format_results["CSV"],
                format_results["Parquet"],
                check_exact=False,
                check_dtype=False,
                rtol=1e-9,
                atol=1e-8,
            )

            match = "PASS"

        except AssertionError as error:

            print(f"Query comparison error: {error}")
            match = "FAIL"

        results[-2]["Result_Match"] = match
        results[-1]["Result_Match"] = match

        print(
            f"{query_name} result validation: {match}"
        )

        if match != "PASS":
            raise ValueError(
                f"{name}: {query_name} results do not match."
            )

    print("\nDataset benchmark completed successfully.")

    print(
        f"Storage reduction: {reduction:.2f}%"
    )

    return results, {
        "status": "PASS",
        "rows": row_count,
        "columns": len(
            connection.execute(
                f"DESCRIBE SELECT * FROM {csv_source}"
            ).fetchall()
        ),
        "total_cost": total_cost,
        "csv_rows": csv_summary[0],
        "parquet_rows": parquet_summary[0],
        "csv_total_cost": csv_summary[1],
        "parquet_total_cost": parquet_summary[1],
        "csv_size_mb": round(
            csv_size / (1024 ** 2), 2
        ),
        "parquet_size_mb": round(
            parquet_size / (1024 ** 2), 2
        ),
        "storage_reduction_percent": round(
            reduction, 2
        ),
        "conversion_time_seconds": round(
            conversion_time, 4
        ),
        "query_count": len(queries),
        "warmup_runs": WARMUP_RUNS,
        "measured_repetitions": REPETITIONS,
    }


# --------------------------------------------------
# MAIN FUNCTION
# --------------------------------------------------

def main():

    connection = duckdb.connect()

    all_results = []
    statuses = {}

    environment = get_environment()

    print("=" * 60)
    print("MULTI-CLOUD CSV VS PARQUET BENCHMARK")
    print("=" * 60)

    print("\nEnvironment:")
    print(
        json.dumps(
            environment,
            indent=4
        )
    )

    for name, config in DATASETS.items():

        try:

            results, summary = process_dataset(
                connection,
                name,
                config,
                environment
            )

            all_results.extend(results)
            statuses[name] = summary

        except Exception as error:

            print(
                f"\n{name} benchmark FAILED: {error}"
            )

            statuses[name] = {
                "status": "FAIL",
                "error": str(error),
            }

    # Save benchmark results.

    if all_results:

        fieldnames = list(all_results[0].keys())

        with open(
            OUTPUT_FILE,
            "w",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames
            )

            writer.writeheader()
            writer.writerows(all_results)

        print(
            f"\nBenchmark results saved: {OUTPUT_FILE}"
        )

    # Save validation summary.

    final_summary = {
        "environment": environment,
        "datasets": statuses,
    }

    with open(
        SUMMARY_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            final_summary,
            file,
            indent=4
        )

    print(
        f"Validation summary saved: {SUMMARY_FILE}"
    )

    # Print final status.

    print("\n" + "=" * 60)
    print("FINAL BENCHMARK STATUS")
    print("=" * 60)

    for name, summary in statuses.items():

        print(
            f"{name}: {summary['status']}"
        )

    connection.close()

    if not statuses or any(
        summary["status"] != "PASS"
        for summary in statuses.values()
    ):

        raise SystemExit(
            "\nOne or more dataset benchmarks failed. "
            "Check the error messages and validation summary."
        )

    print("\nAll dataset benchmarks completed successfully.")


if __name__ == "__main__":
    main()
