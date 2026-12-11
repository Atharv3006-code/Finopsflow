
import duckdb
from pathlib import Path

# Locate project folders
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = BASE_DIR / "data" / "raw" / "focus_sample_100000_data.csv"
DATABASE_DIR = BASE_DIR / "database"
DATABASE_FILE = DATABASE_DIR / "finopsflow.duckdb"

# Check whether dataset exists
if not DATA_FILE.exists():
    raise FileNotFoundError(f"Dataset not found: {DATA_FILE}")

# Create database directory
DATABASE_DIR.mkdir(parents=True, exist_ok=True)

# Connect to DuckDB
con = duckdb.connect(str(DATABASE_FILE))

try:
    print("Loading FOCUS billing dataset...")

    # Import CSV.gz into DuckDB
    csv_path = str(DATA_FILE).replace("\\", "/").replace("'", "''")

    con.execute(f"""
    CREATE OR REPLACE TABLE billing AS
        SELECT *
        FROM read_csv_auto(
            '{csv_path}',
            header = true,
            nullstr = 'NULL',
            sample_size = -1
    )
""")
       

    # Verify records
    count = con.execute(
        "SELECT COUNT(*) FROM billing"
    ).fetchone()[0]

    print("\nDataset loaded successfully!")
    print("Total records:", count)

    # Display database schema
    print("\nDatabase schema:")
    print(con.execute("DESCRIBE billing").fetchdf().to_string(index=False))

finally:
    con.close()

print("\nDuckDB database setup completed!")
