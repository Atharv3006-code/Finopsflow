
from pathlib import Path
import duckdb

con = duckdb.connect()

PROJECT_ROOT = Path(__file__).resolve().parents[1]
file_path = PROJECT_ROOT / "data" / "aws" / "aws_cur_mock.csv"
file_path = file_path.as_posix()

con.execute(f"""
    CREATE VIEW aws_data AS
    SELECT * FROM read_csv_auto('{file_path}')
""")

# 1. Total records and columns
print("Total records:", con.execute(
    "SELECT COUNT(*) FROM aws_data"
).fetchone()[0])

print("Total columns:", len(
    con.execute("SELECT * FROM aws_data LIMIT 0").description
))

# 2. NULL values
columns = [
    "bill/BillingPeriodStartDate",
    "bill/BillingPeriodEndDate",
    "lineItem/UsageAccountId",
    "lineItem/LineItemType",
    "lineItem/ProductCode",
    "lineItem/UsageType",
    "lineItem/Operation",
    "lineItem/UsageAmount",
    "lineItem/UnblendedRate",
    "lineItem/UnblendedCost",
    "product/region",
    "product/servicecode",
    "lineItem/ResourceId",
]

null_conditions = " OR ".join(
    f'"{column}" IS NULL' for column in columns
)

null_count = con.execute(
    f"SELECT COUNT(*) FROM aws_data WHERE {null_conditions}"
).fetchone()[0]

print("Rows containing NULL values:", null_count)

## 3. Duplicate records
# 3. Duplicate records
duplicate_count = con.execute("""
    SELECT COALESCE(SUM(cnt - 1), 0)
    FROM (
        SELECT COUNT(*) AS cnt
        FROM aws_data
        GROUP BY
            "bill/BillingPeriodStartDate",
            "bill/BillingPeriodEndDate",
            "lineItem/UsageAccountId",
            "lineItem/LineItemType",
            "lineItem/ProductCode",
            "lineItem/UsageType",
            "lineItem/Operation",
            "lineItem/UsageAmount",
            "lineItem/UnblendedRate",
            "lineItem/UnblendedCost",
            "product/region",
            "product/servicecode",
            "lineItem/ResourceId"
        HAVING COUNT(*) > 1
    )
""").fetchone()[0]

print("Duplicate records:", duplicate_count)

# 4. Account and service distribution
combinations = con.execute("""
    SELECT COUNT(*)
    FROM (
        SELECT DISTINCT
            "lineItem/UsageAccountId",
            "lineItem/ProductCode"
        FROM aws_data
    )
""").fetchone()[0]

print("Account/service combinations:", combinations)

# 5. Total cost
total_cost = con.execute("""
    SELECT ROUND(SUM("lineItem/UnblendedCost"), 6)
    FROM aws_data
""").fetchone()[0]

print("Total AWS cost:", total_cost)

con.close()
