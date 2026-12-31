
import duckdb
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DB_PATH = os.path.join(BASE_DIR, "database", "finopsflow.duckdb")
SQL_PATH = os.path.join(BASE_DIR, "sql", "cost_analysis.sql")

con = duckdb.connect(DB_PATH)

print("Database connected successfully!")

with open(SQL_PATH, "r") as file:
    sql_script = file.read()

# Execute each SQL statement separately
queries = [
    query.strip()
    for query in sql_script.split(";")
    if query.strip()
]

for i, query in enumerate(queries, 1):
    print("\n" + "=" * 50)
    print(f"QUERY {i} RESULTS")
    print("=" * 50)

    try:
        result = con.execute(query).fetchdf()
        print(result.to_string(index=False))
    except Exception as e:
        print("Error:", e)

con.close()
