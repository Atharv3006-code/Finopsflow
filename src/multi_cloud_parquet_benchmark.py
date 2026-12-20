
from pathlib import Path
import csv
import json
import platform
import time
import sys

import duckdb
import numpy as np
import pandas as pd
from pandas.testing import assert_frame_equal

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = PROJECT_ROOT / "results"
RESULTS_DIR.mkdir(exist_ok=True)

OUTPUT_FILE = RESULTS_DIR / "multi_cloud_benchmark_results.csv"
SUMMARY_FILE = RESULTS_DIR / "multi_cloud_validation_summary.json"

MIN_ROWS = 1_000_000
WARMUP_RUNS = 1
REPETITIONS = 5
COMPRESSION = "ZSTD"

DATASETS = {
    "Azure": {
        "csv": PROJECT_ROOT / "data/azure/azure_billing_1m.csv",
        "parquet": PROJECT_ROOT / "data/azure/azure_billing_1m.parquet",
        "account": "BillingAccountId",
        "service": "ServiceName",
        "region": "Region",
        "date": "ChargePeriodStart",
        "cost": "BilledCost",
    },
    "AWS": {
        "csv": PROJECT_ROOT / "data/aws/aws_cur_mock.csv",
        "parquet": PROJECT_ROOT / "data/aws/aws_cur_mock.parquet",
        "account": "lineItem/UsageAccountId",
        "service": "lineItem/ProductCode",
        "region": "product/region",
        "date": "bill/BillingPeriodStartDate",
        "cost": "lineItem/UnblendedCost",
    },
}


def quote_identifier(name):
    return '"' + name.replace('"', '""') + '"'


def sql_path(path):
    return "'" + str(path).replace("\\", "/").replace("'", "''") + "'"


def get_environment():
    return {
        "OS": platform.platform(),
        "Python": sys.version.split()[0],
        "DuckDB": duckdb.__version__,
        "Pandas": pd.__version__,
        "NumPy": np.__version__,
        "Processor": platform.processor() or "Not reported",
        "Logical_CPU_Count": __import__("os").cpu_count(),
    }


def validate_schema(connection, source, config):
    columns = connection.execute(
        f"DESCRIBE SELECT * FROM {source}"
    ).fetchall()

    actual = {row[0] for row in columns}

    required = {
        config["account"],
        config["service"],
        config["region"],
        config["date"],
        config["cost"],
    }

    missing = required - actual

    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")


def get_summary(connection, source, cost_column):
    return connection.execute(
        f"""
        SELECT
            COUNT(*) AS row_count,
            SUM({quote_identifier(cost_column)}) AS total_cost
        FROM {source}
        """
    ).fetchone()


def compare_summaries(csv_summary, parquet_summary):
    csv_rows, csv_cost = csv_summary
    parquet_rows, parquet_cost = parquet_summary

    if csv_rows != parquet_rows:
        raise ValueError("CSV and Parquet row counts do not match.")

    if not np.isclose(
        csv_cost, parquet_cost, rtol=1e-10, atol=1e-7
    ):
        raise ValueError("CSV and Parquet total costs do not match.")


def build_queries(config):
    cost = quote_identifier(config["cost"])

    definitions = {
        "Service-wise Cost": config["service"],
        "Account-wise Cost": config["account"],
        "Region-wise Cost": config["region"],
    }

    queries = {}

    for name, column in definitions.items():
        group = quote_identifier(column)
        queries[name] = (
            f"SELECT {group} AS category, "
            f"SUM({cost}) AS total_cost "
            f"FROM {{source}} GROUP BY 1 ORDER BY 1"
        )

    date = quote_identifier(config["date"])

    queries["Monthly Cost"] = (
        f"SELECT DATE_TRUNC('month', CAST({date} AS TIMESTAMP)) "
        f"AS category, SUM({cost}) AS total_cost "
        f"FROM {{source}} GROUP BY 1 ORDER BY 1"
    )

    return queries


def run_query(connection, sql):
    return connection.execute(sql).fetchdf()


def benchmark_query(connection, sql):
    # Warm-up execution: excluded from measured averages.
    for _ in range(WARMUP_RUNS):
        run_query(connection, sql)

    execution_times = []
    final_result = None

    for _ in range(REPETITIONS):
        start = time.perf_counter()
        final_result = run_query(connection, sql)
        execution_times.append(time.perf_counter() - start)

    return final_result, sum(execution_times) / len(execution_times)


def process_dataset(connection, name, config, environment):
    print(f"\n--- {name} Benchmark ---")

    csv_file = config["csv"]
    parquet_file = config["parquet"]

    if not csv_file.exists():
        raise FileNotFoundError(f"Missing CSV: {csv_file}")

    if not parquet_file.exists():
        raise FileNotFoundError(f"Missing Parquet: {parquet_file}")

    csv_source = f"read_csv_auto({sql_path(csv_file)})"
    parquet_source = f"read_parquet({sql_path(parquet_file)})"

    validate_schema(connection, csv_source, config)
    validate_schema(connection, parquet_source, config)

    csv_summary = get_summary(
        connection, csv_source, config["cost"]
    )

    parquet_summary = get_summary(
        connection, parquet_source, config["cost"]
    )

    compare_summaries(csv_summary, parquet_summary)

    row_count, total_cost = csv_summary

    if row_count < MIN_ROWS:
        raise ValueError(
            f"{name}: Expected at least {MIN_ROWS:,} rows."
        )

    print(f"CSV rows: {row_count:,}")
    print(f"Parquet rows: {parquet_summary[0]:,}")
    print(f"Total cost: {total_cost:.8f}")
    print("Row count validation: PASS")
    print("Aggregated cost validation: PASS")

    csv_size = csv_file.stat().st_size
    parquet_size = parquet_file.stat().st_size

    reduction = (1 - parquet_size / csv_size) * 100

    queries = build_queries(config)
    results = []

    for query_name, query_template in queries.items():
        format_results = {}

        for format_name, source in [
            ("CSV", csv_source),
            ("Parquet", parquet_source),
        ]:
            sql = query_template.format(source=source)

            frame, average_time = benchmark_query(
                connection, sql
            )

            format_results[format_name] = frame

            results.append({
                "Dataset": name,
                "Query": query_name,
                "Format": format_name,
                "Warmup_Runs": WARMUP_RUNS,
                "Measured_Repetitions": REPETITIONS,
                "Average_Time_Seconds": average_time,
                "Conversion_Time_Seconds": "",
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
            print(f"Comparison error: {error}")
            match = "FAIL"

        results[-2]["Result_Match"] = match
        results[-1]["Result_Match"] = match

        print(f"{query_name} result validation: {match}")

        if match != "PASS":
            raise ValueError(
                f"{name}: {query_name} results do not match."
            )

    # Record conversion time as a separate measurement.
    start = time.perf_counter()

    connection.execute(
        f"COPY (SELECT * FROM {csv_source}) "
        f"TO {sql_path(parquet_file)} "
        f"(FORMAT PARQUET, COMPRESSION '{COMPRESSION}')"
    )

    conversion_time = time.perf_counter() - start

    for result in results:
        result["Conversion_Time_Seconds"] = conversion_time

    print(f"Conversion time: {conversion_time:.4f} seconds")
    print(f"Storage reduction: {reduction:.2f}%")

    return results, {
        "status": "PASS",
        "rows": row_count,
        "columns": len(connection.execute(
            f"DESCRIBE SELECT * FROM {csv_source}"
        ).fetchall()),
        "total_cost": total_cost,
        "csv_rows": csv_summary[0],
        "parquet_rows": parquet_summary[0],
        "csv_total_cost": csv_summary[1],
        "parquet_total_cost": parquet_summary[1],
        "csv_size_mb": round(csv_size / (1024 ** 2), 2),
        "parquet_size_mb": round(parquet_size / (1024 ** 2), 2),
        "storage_reduction_percent": round(reduction, 2),
        "query_count": len(queries),
        "warmup_runs": WARMUP_RUNS,
        "measured_repetitions": REPETITIONS,
    }


def main():
    connection = duckdb.connect()
    all_results = []
    statuses = {}

    environment = get_environment()

    print("MULTI-CLOUD PARQUET BENCHMARK")
    print("\nEnvironment:")
    print(json.dumps(environment, indent=4))

    for name, config in DATASETS.items():
        try:
            results, summary = process_dataset(
                connection, name, config, environment
            )
            all_results.extend(results)
            statuses[name] = summary

        except Exception as error:
            statuses[name] = {
                "status": "FAIL",
                "error": str(error),
            }
            print(f"\n{name} benchmark FAILED: {error}")

    connection.close()

    if all_results:
        with open(
            OUTPUT_FILE, "w", newline="", encoding="utf-8"
        ) as file:
            writer = csv.DictWriter(
                file, fieldnames=all_results[0].keys()
            )
            writer.writeheader()
            writer.writerows(all_results)

    summary = {
        "environment": environment,
        "benchmark_settings": {
            "warmup_runs": WARMUP_RUNS,
            "measured_repetitions": REPETITIONS,
            "minimum_rows": MIN_ROWS,
            "compression": COMPRESSION,
        },
        "datasets": statuses,
        "overall_status": (
            "PASS"
            if all(
                statuses.get(name, {}).get("status") == "PASS"
                for name in DATASETS
            )
            else "PARTIAL_OR_FAILED"
        ),
    }

    SUMMARY_FILE.write_text(
        json.dumps(summary, indent=4),
        encoding="utf-8",
    )

    print("\n--- FINAL BENCHMARK STATUS ---")

    for name, status in statuses.items():
        print(f"{name}: {status['status']}")

    print(f"Results CSV: {OUTPUT_FILE}")
    print(f"Validation summary: {SUMMARY_FILE}")
    print(f"Overall: {summary['overall_status']}")


if __name__ == "__main__":
    main()
