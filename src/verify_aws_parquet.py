
from pathlib import Path
import duckdb

BASE_DIR = Path(__file__).resolve().parent.parent

CSV_FILE = BASE_DIR / "data" / "aws" / "aws_cur_mock.csv"
PARQUET_FILE = BASE_DIR / "data" / "aws" / "aws_cur_mock.parquet"

con = duckdb.connect()

csv_path = str(CSV_FILE).replace("\\", "/").replace("'", "''")
parquet_path = str(PARQUET_FILE).replace("\\", "/").replace("'", "''")

csv_result = con.execute(f"""
    SELECT
        COUNT(*),
        SUM("lineItem/UnblendedCost")
    FROM read_csv_auto('{csv_path}')
""").fetchone()

parquet_result = con.execute(f"""
    SELECT
        COUNT(*),
        SUM("lineItem/UnblendedCost")
    FROM read_parquet('{parquet_path}')
""").fetchone()

print("========== CSV vs PARQUET ==========")
print("CSV records:", csv_result[0])
print("Parquet records:", parquet_result[0])

print("CSV total cost:", round(csv_result[1], 6))
print("Parquet total cost:", round(parquet_result[1], 6))

print("\nRecord count matches:", csv_result[0] == parquet_result[0])
print(
    "Cost matches:",
    round(csv_result[1], 6) == round(parquet_result[1], 6)
)

print("\nCSV size (MB):", round(CSV_FILE.stat().st_size / (1024 * 1024), 2))
print(
    "Parquet size (MB):",
    round(PARQUET_FILE.stat().st_size / (1024 * 1024), 2)
)

con.close()
