
from pathlib import Path
import duckdb

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

CSV_FILE = BASE_DIR / "data" / "aws" / "aws_cur_mock.csv"
PARQUET_FILE = BASE_DIR / "data" / "aws" / "aws_cur_mock.parquet"

DATABASE_DIR = BASE_DIR / "database"
DATABASE_DIR.mkdir(parents=True, exist_ok=True)

DATABASE_FILE = DATABASE_DIR / "finopsflow.duckdb"


def sql_path(path):
    """Safely format a file path for a DuckDB SQL statement."""
    return str(path).replace("\\", "/").replace("'", "''")


def main():
    if not CSV_FILE.exists():
        raise FileNotFoundError(f"AWS CSV not found: {CSV_FILE}")

    con = duckdb.connect(str(DATABASE_FILE))

    try:
        # 1. Load CSV into a separate DuckDB table
        csv_path = sql_path(CSV_FILE)

        con.execute(f"""
            CREATE OR REPLACE TABLE aws_billing AS
            SELECT * REPLACE (
                CAST("lineItem/UsageAccountId" AS VARCHAR)
                AS "lineItem/UsageAccountId"
)
FROM read_csv_auto('{csv_path}', header = true)
        """)

        print("\nAWS CSV ingestion completed.")

        # 2. Record count
        record_count = con.execute(
            "SELECT COUNT(*) FROM aws_billing"
        ).fetchone()[0]

        # 3. Schema validation
        schema = con.execute(
            "DESCRIBE aws_billing"
        ).fetchall()

        print("\n--- SCHEMA ---")
        for column in schema:
            print(f"{column[0]} : {column[1]}")

        # 4. NULL checks
        columns = [column[0] for column in schema]

        null_results = {}

        for column in columns:
            quoted_column = '"' + column.replace('"', '""') + '"'

            null_count = con.execute(
                f"""
                SELECT COUNT(*)
                FROM aws_billing
                WHERE {quoted_column} IS NULL
                """
            ).fetchone()[0]

            null_results[column] = null_count

        total_nulls = sum(null_results.values())

        # 5. Duplicate check across all columns
                # 5. Duplicate check across all columns
        distinct_count = con.execute("""
            SELECT COUNT(*)
            FROM (
                SELECT DISTINCT *
                FROM aws_billing
            )
        """).fetchone()[0]

        duplicate_count = record_count - distinct_count
        

        # 6. Cost totals
        total_cost = con.execute("""
            SELECT ROUND(
                SUM("lineItem/UnblendedCost"), 6
            )
            FROM aws_billing
        """).fetchone()[0]

        # 7. Service-wise cost analysis
        service_costs = con.execute("""
            SELECT
                "lineItem/ProductCode",
                COUNT(*) AS records,
                ROUND(SUM("lineItem/UnblendedCost"), 6) AS total_cost
            FROM aws_billing
            GROUP BY "lineItem/ProductCode"
            ORDER BY total_cost DESC
        """).fetchall()

        # 8. Account-wise cost analysis
        account_costs = con.execute("""
            SELECT
                "lineItem/UsageAccountId",
                COUNT(*) AS records,
                ROUND(SUM("lineItem/UnblendedCost"), 6) AS total_cost
            FROM aws_billing
            GROUP BY "lineItem/UsageAccountId"
            ORDER BY total_cost DESC
        """).fetchall()

        # 9. Convert the ingested table to Parquet
        parquet_path = sql_path(PARQUET_FILE)

        con.execute(f"""
            COPY aws_billing
            TO '{parquet_path}'
            (FORMAT PARQUET)
        """)

        print("\nParquet conversion completed.")

        # 10. Display validation results
        print("\n========== AWS VALIDATION REPORT ==========")
        print(f"Record count       : {record_count}")
        print(f"Column count       : {len(columns)}")
        print(f"Total NULL values  : {total_nulls}")
        print(f"Duplicate records  : {duplicate_count}")
        print(f"Total AWS cost     : {total_cost}")

        print("\n--- NULL VALUES BY COLUMN ---")
        for column, count in null_results.items():
            print(f"{column}: {count}")

        print("\n--- SERVICE-WISE COST ---")
        for row in service_costs:
            print(row)

        print("\n--- ACCOUNT-WISE COST ---")
        for row in account_costs:
            print(row)

        print("\n===========================================")
        print("AWS ingestion pipeline completed.")

    finally:
        con.close()


if __name__ == "__main__":
    main()
