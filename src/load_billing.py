
import duckdb
from pathlib import Path

# Locate project folders
BASE_DIR = Path(__file__).resolve().parent.parent

<<<<<<< HEAD
DATASET_FILE = BASE_DIR / "data" / "raw" / "focus_sample_100000_data.csv"

DATABASE_DIR = BASE_DIR / "database"
DATABASE_DIR.mkdir(parents=True, exist_ok=True)

DATABASE_FILE = DATABASE_DIR / "finopsflow.duckdb"
EXPECTED_RECORDS = 100000
EXPECTED_COLUMNS = 44


def main():
    # Check whether dataset exists
    if not DATASET_FILE.is_file():
        raise FileNotFoundError(
            f"Dataset not found: {DATASET_FILE}"
        )

    # Check whether dataset is accessible
    if not DATASET_FILE.exists() or DATASET_FILE.stat().st_size == 0:
        raise ValueError("Dataset is empty or inaccessible.")

    # Create database directory
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    con = None

    try:
        print("Loading FOCUS billing dataset...")
        print(f"Dataset: {DATASET_FILE.name}")

        # Connect to DuckDB
        con = duckdb.connect(str(DATABASE_FILE))

        csv_path = str(DATASET_FILE).replace("\\", "/").replace("'", "''")

        # Import CSV into DuckDB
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

=======
DATASET_FILE = BASE_DIR / "data" / "billing.csv"
DATABASE_DIR = BASE_DIR / "database"
DATABASE_FILE = DATABASE_DIR / "finopsflow.duckdb"

EXPECTED_RECORDS = 100000
EXPECTED_COLUMNS = 44


def main():
    # Check whether dataset exists
    if not DATASET_FILE.is_file():
        raise FileNotFoundError(
            f"Dataset not found: {DATASET_FILE}"
        )

    # Check whether dataset is accessible
    if not DATASET_FILE.exists() or DATASET_FILE.stat().st_size == 0:
        raise ValueError("Dataset is empty or inaccessible.")

    # Create database directory
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    con = None

    try:
        print("Loading FOCUS billing dataset...")
        print(f"Dataset: {DATASET_FILE.name}")

        # Connect to DuckDB
        con = duckdb.connect(str(DATABASE_FILE))

        csv_path = str(DATASET_FILE).replace("\\", "/").replace("'", "''")

        # Import CSV into DuckDB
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

>>>>>>> f30ba51 (Improve billing data ingestion and validation)
        # Validate record count
        count = con.execute(
            "SELECT COUNT(*) FROM billing"
        ).fetchone()[0]

        # Validate column count
        columns = len(
            con.execute("DESCRIBE billing").fetchall()
        )

        print("\nIngestion Results")
        print("-------------------------")
        print("Total records:", count)
        print("Total columns:", columns)

        if count != EXPECTED_RECORDS:
            raise ValueError(
                f"Record validation failed! Expected "
                f"{EXPECTED_RECORDS}, got {count}."
            )

        if columns != EXPECTED_COLUMNS:
            raise ValueError(
                f"Schema validation failed! Expected "
                f"{EXPECTED_COLUMNS} columns, got {columns}."
            )

        print("\nValidation successful!")
        print("Record count: PASSED")
        print("Column count: PASSED")

        print("\nDatabase schema:")
        print(
            con.execute("DESCRIBE billing")
            .fetchdf()
            .to_string(index=False)
        )

        print("\nDuckDB database setup completed!")

    except Exception as error:
        print(f"\nERROR: Billing data ingestion failed: {error}")
        raise

    finally:
        if con is not None:
            con.close()


if __name__ == "__main__":
    main()
