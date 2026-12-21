from pathlib import Path

import duckdb

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DB_PATH = PROJECT_ROOT / "database" / "finopsflow.duckdb"
SQL_PATH = PROJECT_ROOT / "sql" / "azure_large_dataset_validation.sql"
CSV_PATH = PROJECT_ROOT / "data" / "raw" / "azure_billing_1m.csv"
PARQUET_PATH = PROJECT_ROOT / "data" / "parquet" / "azure_billing_1m.parquet"

for path in (DB_PATH, SQL_PATH, CSV_PATH, PARQUET_PATH):
    if not path.exists():
        raise FileNotFoundError(f"Required file not found: {path}")

con = duckdb.connect(str(DB_PATH), read_only=True)

try:
    print(f"Connected to shared FinOpsFlow database: {DB_PATH}")

    sql_commands = SQL_PATH.read_text(encoding="utf-8")
    sql_commands = sql_commands.replace(
        "__CSV_PATH__",
        str(CSV_PATH).replace("\\", "/").replace("'", "''")
    )
    sql_commands = sql_commands.replace(
        "__PARQUET_PATH__",
        str(PARQUET_PATH).replace("\\", "/").replace("'", "''")
    )

    statements = con.extract_statements(sql_commands)

    if len(statements) != 16:
        raise RuntimeError(
            f"Expected 16 SQL validation statements, found {len(statements)}."
        )

    for i, statement in enumerate(statements, start=1):
        print(f"\\nExecuting SQL statement {i}...")
        result = con.execute(statement.query)

        if result.description:
            output = result.fetchdf()
            print(output.to_string(index=False))

            if "validation_status" in output.columns:
                statuses = output["validation_status"].astype(str).str.upper()
                if statuses.empty or not statuses.eq("PASS").all():
                    raise RuntimeError(
                        "CSV vs Parquet billing-cost validation FAILED."
                    )

    print("\\nAll 16 SQL validation statements passed.")

finally:
    con.close()
