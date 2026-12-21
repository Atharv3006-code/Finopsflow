
from pathlib import Path
import duckdb

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DB_PATH = PROJECT_ROOT / "azure_billing.duckdb"
SQL_PATH = PROJECT_ROOT / "sql" / "azure_large_dataset_validation.sql"

if not DB_PATH.exists():
    raise FileNotFoundError(f"Database not found: {DB_PATH}")

if not SQL_PATH.exists():
    raise FileNotFoundError(f"SQL file not found: {SQL_PATH}")

con = duckdb.connect(str(DB_PATH))

try:
    print("Connected to Azure DuckDB database!")

    sql_commands = SQL_PATH.read_text(encoding="utf-8")

    statements = con.extract_statements(sql_commands)

    for i, statement in enumerate(statements, start=1):
        print(f"\nExecuting SQL statement {i}...")

        result = con.execute(statement.query)

        if result.description:
            print(result.fetchdf().to_string(index=False))

    print("\nSQL validation completed successfully!")

finally:
    con.close()
