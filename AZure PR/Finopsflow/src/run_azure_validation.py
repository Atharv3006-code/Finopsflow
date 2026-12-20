
import duckdb
import re
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "finopsflow.duckdb"
SQL_PATH = BASE_DIR / "sql" / "azure_large_dataset_validation.sql"

def run_validation():

    if not DB_PATH.exists():
        print("DuckDB database not found:", DB_PATH)
        return

    if not SQL_PATH.exists():
        print("SQL file not found:", SQL_PATH)
        return

    # Connect to database
    con = duckdb.connect(str(DB_PATH), read_only=True)

    try:
        # Read SQL file
        sql_text = SQL_PATH.read_text(encoding="utf-8")

        # Extract query blocks
        pattern = r"^-- \[(Q\d+)\] (.*)$"
        blocks = re.split(pattern, sql_text, flags=re.MULTILINE)

        if len(blocks) < 4:
            print("No SQL queries found.")
            return

        print("=" * 65)
        print("FINOPSFLOW - AZURE SQL VALIDATION")
        print("=" * 65)

        # Execute each query
        for i in range(1, len(blocks), 3):

            query_id = blocks[i]
            title = blocks[i + 1].strip()
            query_body = blocks[i + 2]

            # Remove SQL comments
            query = "\n".join(
                line for line in query_body.splitlines()
                if not line.strip().startswith("--")
            ).strip().rstrip(";")

            if not query:
                continue

            print(f"\n{query_id}: {title}")
            print("-" * 65)

            try:
                result = con.execute(query)

                columns = [desc[0] for desc in result.description]
                rows = result.fetchall()

                print(" | ".join(columns))
                print("-" * 65)

                for row in rows:
                    print(" | ".join(
                        str(value) if value is not None else "NULL"
                        for value in row
                    ))

                print(f"\nRows returned: {len(rows)}")

            except Exception as error:
                print("Query failed:", error)
                break

        print("\n" + "=" * 65)
        print("SQL VALIDATION FINISHED")
        print("=" * 65)

    finally:
        con.close()


if __name__ == "__main__":
    run_validation()
