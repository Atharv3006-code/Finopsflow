
import duckdb
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE_FILE = BASE_DIR / "database" / "finopsflow.duckdb"
SQL_FILE = BASE_DIR / "sql" / "billing_queries.sql"

con = duckdb.connect(str(DATABASE_FILE), read_only=True)

try:
    sql_content = SQL_FILE.read_text(encoding="utf-8")

    queries = [
        query.strip()
        for query in sql_content.split(";")
        if query.strip()
    ]

    for i, query in enumerate(queries, start=1):
        print(f"\n{'=' * 50}")
        print(f"QUERY {i}")
        print("=" * 50)

        result = con.execute(query).fetchdf()
        print(result.to_string(index=False))

finally:
    con.close()
