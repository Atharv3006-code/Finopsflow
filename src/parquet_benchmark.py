

"""
FinOpsFlow - CSV vs Parquet Performance Benchmark
"""

import duckdb
import csv
import time
import statistics
from pathlib import Path

# 1. Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
RESULTS_DIR = PROJECT_ROOT / "results"

CSV_FILE = DATA_DIR / "raw" / "focus_sample_100000_data.csv"
PARQUET_FILE = DATA_DIR / "billing.parquet"
RESULT_FILE = RESULTS_DIR / "benchmark_results.csv"

RESULTS_DIR.mkdir(exist_ok=True)

if not CSV_FILE.exists():
    raise FileNotFoundError(f"Dataset not found: {CSV_FILE}")

con = duckdb.connect()

# Consistent CSV reader configuration
csv_source = (
    f"read_csv_auto('{CSV_FILE.as_posix()}', "
    "nullstr=['NULL', 'null', ''], "
    "types={'SubAccountId': 'VARCHAR', 'BillingAccountId': 'VARCHAR'})"
)
parquet_source = f"read_parquet('{PARQUET_FILE.as_posix()}')"

print("=" * 55)
print("FINOPSFLOW CSV VS PARQUET BENCHMARK")
print("=" * 55)

# 2. Convert CSV to Parquet
print("\n1. Converting CSV to Parquet...")

start = time.perf_counter()

con.execute(f"""
    COPY (
        SELECT * FROM {csv_source}
    )
    TO '{PARQUET_FILE.as_posix()}'
    (FORMAT PARQUET, COMPRESSION ZSTD)
""")

conversion_time = time.perf_counter() - start

print(f"Parquet created: {PARQUET_FILE}")
print(f"Conversion time: {conversion_time:.4f} seconds")

# 3. Verify row and column counts
print("\n2. Verifying datasets...")

# Check row counts
csv_rows = con.execute(
    f"SELECT COUNT(*) FROM {csv_source}"
).fetchone()[0]

parquet_rows = con.execute(
    f"SELECT COUNT(*) FROM {parquet_source}"
).fetchone()[0]

# Check column names
csv_schema = con.execute(
    f"DESCRIBE SELECT * FROM {csv_source}"
).fetchall()

parquet_schema = con.execute(
    f"DESCRIBE SELECT * FROM {parquet_source}"
).fetchall()

csv_columns = len(csv_schema)
parquet_columns = len(parquet_schema)

csv_column_names = [col[0] for col in csv_schema]
parquet_column_names = [col[0] for col in parquet_schema]

print(f"CSV: {csv_rows} rows, {csv_columns} columns")
print(f"Parquet: {parquet_rows} rows, {parquet_columns} columns")

if csv_rows != parquet_rows:
    raise ValueError("Row count mismatch!")

if csv_column_names != parquet_column_names:
    raise ValueError("Column names mismatch!")

# Compare actual data values
csv_data = con.execute(
    f"SELECT * FROM {csv_source} ORDER BY ALL"
).fetchall()

parquet_data = con.execute(
    f"SELECT * FROM {parquet_source} ORDER BY ALL"
).fetchall()

if csv_data != parquet_data:
    raise ValueError("Data values mismatch!")

print("Verification: PASSED")
print("Rows, column names and data values match!")
# 4. Compare file sizes
csv_size = CSV_FILE.stat().st_size
parquet_size = PARQUET_FILE.stat().st_size

reduction = (1 - parquet_size / csv_size) * 100

print("\n3. File Size Comparison")
print(f"CSV size: {csv_size / (1024 * 1024):.2f} MB")
print(f"Parquet size: {parquet_size / (1024 * 1024):.2f} MB")
print(f"Size reduction: {reduction:.2f}%")

# 5. OLAP analytical queries
queries = {
    "Provider-wise Cost": """
        SELECT ProviderName, SUM(BilledCost)
        FROM {source}
        GROUP BY ProviderName
    """,

    "Service-wise Cost": """
        SELECT ServiceName, SUM(BilledCost)
        FROM {source}
        GROUP BY ServiceName
        ORDER BY SUM(BilledCost) DESC
    """,

    "Region-wise Cost": """
        SELECT RegionName, SUM(BilledCost)
        FROM {source}
        GROUP BY RegionName
    """,

    "Billing Currency Analysis": """
        SELECT BillingCurrency, SUM(BilledCost)
        FROM {source}
        GROUP BY BillingCurrency
    """
}

# 6. Benchmark query execution
def benchmark(source, query, repetitions=5):
    times = []

    for _ in range(repetitions):
        start = time.perf_counter()

        con.execute(query.format(source=source)).fetchall()

        elapsed = time.perf_counter() - start
        times.append(elapsed)

    return statistics.mean(times)


print("\n4. OLAP Query Performance")

results = []

sources = {
    "CSV": csv_source,
    "Parquet": parquet_source
}

for query_name, query in queries.items():

    print(f"\n{query_name}")

    for format_name, source in sources.items():

        avg_time = benchmark(source, query)

        print(f"{format_name}: {avg_time:.6f} seconds")

        results.append({
            "Query": query_name,
            "Format": format_name,
            "Average_Time_Seconds": round(avg_time, 6),
            "Repetitions": 5
        })

# 7. Save benchmark results
with open(RESULT_FILE, "w", newline="", encoding="utf-8") as file:

    writer = csv.DictWriter(
        file,
        fieldnames=[
            "Query",
            "Format",
            "Average_Time_Seconds",
            "Repetitions"
        ]
    )

    writer.writeheader()
    writer.writerows(results)

print("\n5. Benchmark completed!")
print(f"Results saved: {RESULT_FILE}")

print("\nFinal Verification")
print("Rows match:", csv_rows == parquet_rows)
print("Columns match:", csv_columns == parquet_columns)
print(f"File size reduction: {reduction:.2f}%")

con.close()
