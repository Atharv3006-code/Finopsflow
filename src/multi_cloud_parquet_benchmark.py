
from pathlib import Path
import time
import csv
import duckdb
import pandas as pd
from pandas.testing import assert_frame_equal

# Project folders
PROJECT_ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = PROJECT_ROOT / "results"
RESULTS_DIR.mkdir(exist_ok=True)

OUTPUT_FILE = RESULTS_DIR / "multi_cloud_benchmark_results.csv"

# Benchmark settings
MIN_ROWS = 1_000_000
REPETITIONS = 5

# Dataset configurations
DATASETS = {
    "Azure": {
        "csv": PROJECT_ROOT / "data" / "azure" / "azure_billing_1m.csv",
        "parquet": PROJECT_ROOT / "data" / "azure" / "azure_billing_1m.parquet",
        "account": "BillingAccountId",
        "service": "ServiceName",
        "region": "Region",
        "date": "ChargePeriodStart",
        "cost": "BilledCost",
    },
    "AWS": {
        "csv": PROJECT_ROOT / "data" / "aws" / "aws_cur_mock.csv",
        "parquet": PROJECT_ROOT / "data" / "aws" / "aws_cur_mock.parquet",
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


def run_benchmark():
    connection = duckdb.connect()
    all_results = []

    for dataset_name, config in DATASETS.items():
        csv_file = config["csv"]
        parquet_file = config["parquet"]

        print(f"\n--- {dataset_name} Benchmark ---")

        if not csv_file.exists():
            print("CSV file not found. Skipping this dataset.")
            continue

        # Count and validate records
        csv_source = f"read_csv_auto({sql_path(csv_file)})"
        row_count = connection.execute(
            f"SELECT COUNT(*) FROM {csv_source}"
        ).fetchone()[0]

        print(f"CSV records: {row_count:,}")

        if row_count < MIN_ROWS:
            print("Dataset has fewer than 1 million records. Skipping.")
            continue

        # Convert CSV to Parquet
        start = time.perf_counter()

        connection.execute(
            f"COPY (SELECT * FROM {csv_source}) "
            f"TO {sql_path(parquet_file)} "
            "(FORMAT PARQUET, COMPRESSION ZSTD)"
        )

        conversion_time = time.perf_counter() - start

        csv_size = csv_file.stat().st_size
        parquet_size = parquet_file.stat().st_size
        reduction = (1 - parquet_size / csv_size) * 100

        print(f"Conversion time: {conversion_time:.4f} seconds")
        print(f"CSV size: {csv_size / (1024**2):.2f} MB")
        print(f"Parquet size: {parquet_size / (1024**2):.2f} MB")
        print(f"Storage reduction: {reduction:.2f}%")

        parquet_source = f"read_parquet({sql_path(parquet_file)})"

        # Check row counts
        parquet_rows = connection.execute(
            f"SELECT COUNT(*) FROM {parquet_source}"
        ).fetchone()[0]

        if row_count != parquet_rows:
            raise ValueError(f"{dataset_name}: Row counts do not match!")

        print("Row count validation: PASSED")

        # Benchmark query definitions
        queries = {
            "Service-wise Cost": (
                config["service"], None
            ),
            "Account-wise Cost": (
                config["account"], None
            ),
            "Region-wise Cost": (
                config["region"], None
            ),
            "Monthly Cost": (
                config["date"], "monthly"
            ),
        }

        for query_name, (column, query_type) in queries.items():

            cost_column = quote_identifier(config["cost"])

            if query_type == "monthly":
                group_expression = (
                    f"DATE_TRUNC('month', "
                    f"CAST({quote_identifier(column)} AS TIMESTAMP))"
                )
            else:
                group_expression = quote_identifier(column)

            sql = (
                f"SELECT {group_expression} AS category, "
                f"SUM({cost_column}) AS total_cost "
                f"FROM {{source}} "
                f"GROUP BY 1 ORDER BY 1"
            )

            source_results = {}

            for format_name, source in [
                ("CSV", csv_source),
                ("Parquet", parquet_source),
            ]:
                execution_times = []
                final_result = None

                for _ in range(REPETITIONS):
                    start = time.perf_counter()

                    final_result = connection.execute(
                        sql.format(source=source)
                    ).fetchdf()

                    execution_times.append(
                        time.perf_counter() - start
                    )

                source_results[format_name] = final_result
                average_time = sum(execution_times) / REPETITIONS

                all_results.append({
                    "Dataset": dataset_name,
                    "Query": query_name,
                    "Format": format_name,
                    "Average_Time_Seconds": average_time,
                    "Repetitions": REPETITIONS,
                    "Conversion_Time_Seconds": conversion_time,
                    "CSV_Size_MB": csv_size / (1024**2),
                    "Parquet_Size_MB": parquet_size / (1024**2),
                    "Storage_Reduction_Percent": reduction,
                    "Result_Match": "",
                })

                print(
                    f"{query_name} | {format_name}: "
                    f"{average_time:.6f} seconds"
                )

            # Verify CSV and Parquet query results
            try:
                assert_frame_equal(
                    source_results["CSV"],
                    source_results["Parquet"],
                    check_exact=False,
                    check_dtype=False,
                    rtol=1e-9,
                    atol=1e-8,
                )
                match = "PASS"
            except AssertionError:
                match = "FAIL"

            for result in all_results[-2:]:
                result["Result_Match"] = match

            print(f"{query_name} result validation: {match}")

            if match == "FAIL":
                raise ValueError(
                    f"{dataset_name} {query_name}: Results do not match!"
                )

    connection.close()

    if not all_results:
        print("\nNo eligible datasets found.")
        return

    # Save benchmark results
    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file, fieldnames=all_results[0].keys()
        )
        writer.writeheader()
        writer.writerows(all_results)

    print(f"\nBenchmark completed successfully!")
    print(f"Results saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    run_benchmark()
