
from pathlib import Path
import duckdb
import sys

# ==================================================
# 1. PROJECT PATH CONFIGURATION
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

# Check both possible CSV locations
POSSIBLE_INPUT_PATHS = [
    PROJECT_ROOT / "data" / "azure_billing_1m.csv",
    PROJECT_ROOT / "data" / "raw" / "azure_billing_1m.csv",
]

INPUT_CSV = None

for path in POSSIBLE_INPUT_PATHS:
    if path.is_file():
        INPUT_CSV = path
        break

# If not found, search inside the data folder
if INPUT_CSV is None:
    data_folder = PROJECT_ROOT / "data"

    if data_folder.exists():
        matches = list(
            data_folder.rglob("azure_billing_1m.csv")
        )

        if len(matches) == 1:
            INPUT_CSV = matches[0]
        elif len(matches) > 1:
            print("Multiple CSV files found:")
            for match in matches:
                print(match)
            sys.exit("Please keep one source file or specify its path.")

if INPUT_CSV is None:
    print("ERROR: Azure CSV file not found.")
    print("Project folder:", PROJECT_ROOT)
    print("Expected location:")
    print(PROJECT_ROOT / "data" / "azure_billing_1m.csv")
    sys.exit(1)


# Output paths
OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_PARQUET = (
    OUTPUT_DIR / "azure_focus_normalized.parquet"
)

DATABASE_DIR = PROJECT_ROOT / "database"
DATABASE_PATH = DATABASE_DIR / "finopsflow.duckdb"

TABLE_NAME = "azure_focus_normalized"


# ==================================================
# 2. EXPECTED AZURE SOURCE COLUMNS
# ==================================================

EXPECTED_COLUMNS = [
    "BillingAccountId",
    "SubAccountId",
    "ProviderName",
    "ServiceName",
    "ResourceId",
    "Region",
    "UsageQuantity",
    "UsageUnit",
    "BillingCurrency",
    "BilledCost",
    "ChargePeriodStart",
    "ChargePeriodEnd"
]


# ==================================================
# 3. MAIN NORMALIZATION FUNCTION
# ==================================================

def main():

    print("=" * 55)
    print("AZURE FOCUS NORMALIZATION")
    print("=" * 55)

    print("\nProject folder:", PROJECT_ROOT)
    print("Input CSV:", INPUT_CSV)

    # Create output folders
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    # Connect to existing project database
    con = duckdb.connect(str(DATABASE_PATH))

    try:

        # ------------------------------------------
        # STEP 1: READ AZURE CSV
        # ------------------------------------------

        csv_path = str(INPUT_CSV).replace("\\", "/").replace("'", "''")

        con.execute(f"""
            CREATE OR REPLACE TEMP VIEW azure_source AS
            SELECT *
            FROM read_csv_auto(
                '{csv_path}',
                header = true,
                sample_size = -1
            )
        """)

        source_count = con.execute("""
            SELECT COUNT(*)
            FROM azure_source
        """).fetchone()[0]

        print("\nSource CSV loaded successfully.")
        print("Total source records:", source_count)

        # ------------------------------------------
        # STEP 2: VALIDATE SOURCE COLUMNS
        # ------------------------------------------

        source_columns = [
            row[0]
            for row in con.execute(
                "DESCRIBE SELECT * FROM azure_source"
            ).fetchall()
        ]

        missing_columns = [
            col for col in EXPECTED_COLUMNS
            if col not in source_columns
        ]

        if missing_columns:
            raise ValueError(
                f"Missing source columns: {missing_columns}"
            )

        print("\nSource schema validation: PASSED")

        # ------------------------------------------
        # STEP 3: NORMALIZE AZURE TO FOCUS
        # ------------------------------------------

        con.execute(f"""
            CREATE OR REPLACE TABLE {TABLE_NAME} AS

            SELECT

                CAST(BillingAccountId AS VARCHAR)
                    AS BillingAccountId,

                CAST(SubAccountId AS VARCHAR)
                    AS SubAccountId,

                CAST(ProviderName AS VARCHAR)
                    AS ProviderName,

                CAST(ServiceName AS VARCHAR)
                    AS ServiceName,

                CAST(ResourceId AS VARCHAR)
                    AS ResourceId,

                CAST(Region AS VARCHAR)
                    AS RegionId,

                TRY_CAST(
                    UsageQuantity AS DECIMAL(38, 10)
                ) AS ConsumedQuantity,

                CAST(UsageUnit AS VARCHAR)
                    AS ConsumedUnit,

                CAST(BillingCurrency AS VARCHAR)
                    AS BillingCurrency,

                TRY_CAST(
                    BilledCost AS DECIMAL(38, 10)
                ) AS BilledCost,

                TRY_CAST(
                    BilledCost AS DECIMAL(38, 10)
                ) AS EffectiveCost,

                TRY_CAST(
                    ChargePeriodStart AS TIMESTAMP
                ) AS ChargePeriodStart,

                TRY_CAST(
                    ChargePeriodEnd AS TIMESTAMP
                ) AS ChargePeriodEnd

            FROM azure_source
        """)

        print("Azure-to-FOCUS normalization: COMPLETED")

        # ------------------------------------------
        # STEP 4: VALIDATE NORMALIZED DATA
        # ------------------------------------------

        validation = con.execute(f"""
            SELECT

                COUNT(*) AS total_rows,

                COUNT(*) FILTER (
                    WHERE BillingAccountId IS NULL
                       OR SubAccountId IS NULL
                       OR ProviderName IS NULL
                       OR ServiceName IS NULL
                       OR ResourceId IS NULL
                       OR RegionId IS NULL
                       OR ConsumedQuantity IS NULL
                       OR ConsumedUnit IS NULL
                       OR BillingCurrency IS NULL
                       OR BilledCost IS NULL
                       OR ChargePeriodStart IS NULL
                       OR ChargePeriodEnd IS NULL
                ) AS invalid_records,

                COUNT(*) FILTER (
                    WHERE ChargePeriodStart >= ChargePeriodEnd
                ) AS invalid_charge_periods,

                COUNT(*) FILTER (
                    WHERE EffectiveCost IS DISTINCT FROM BilledCost
                ) AS cost_mismatches

            FROM {TABLE_NAME}
        """).fetchone()

        total_rows = validation[0]
        invalid_records = validation[1]
        invalid_periods = validation[2]
        cost_mismatches = validation[3]

        print("\n" + "=" * 45)
        print("NORMALIZATION VALIDATION REPORT")
        print("=" * 45)

        print("Source records:", source_count)
        print("Normalized records:", total_rows)
        print("Invalid records:", invalid_records)
        print("Invalid charge periods:", invalid_periods)
        print("EffectiveCost mismatches:", cost_mismatches)

        if total_rows != source_count:
            raise ValueError("Source and normalized row counts differ.")

        if invalid_records > 0:
            raise ValueError("Invalid or missing normalized values found.")

        if invalid_periods > 0:
            raise ValueError("Invalid charge periods found.")

        if cost_mismatches > 0:
            raise ValueError("EffectiveCost validation failed.")

        print("\nData validation: PASSED")

        # ------------------------------------------
        # STEP 5: EXPORT NORMALIZED PARQUET
        # ------------------------------------------

        parquet_path = (
            str(OUTPUT_PARQUET)
            .replace("\\", "/")
            .replace("'", "''")
        )

        con.execute(f"""
            COPY {TABLE_NAME}
            TO '{parquet_path}'
            (FORMAT PARQUET, COMPRESSION ZSTD)
        """)

        print("\nParquet export: COMPLETED")
        print("Output:", OUTPUT_PARQUET)

        # ------------------------------------------
        # STEP 6: VERIFY PARQUET
        # ------------------------------------------

        parquet_count = con.execute(
            "SELECT COUNT(*) FROM read_parquet(?)",
            [str(OUTPUT_PARQUET)]
        ).fetchone()[0]

        print("Parquet records:", parquet_count)

        if parquet_count != total_rows:
            raise ValueError("Parquet record count mismatch.")

        print("\nParquet validation: PASSED")

        # ------------------------------------------
        # STEP 7: DISPLAY FINAL SCHEMA
        # ------------------------------------------

        print("\nFINAL NORMALIZED FOCUS SCHEMA")

        schema = con.execute(f"""
            DESCRIBE {TABLE_NAME}
        """).fetchall()

        for column in schema:
            print(column[0], ":", column[1])

        print("\nDuckDB database:", DATABASE_PATH)
        print("DuckDB table:", TABLE_NAME)

        print("\n" + "=" * 45)
        print("AZURE FOCUS NORMALIZATION SUCCESSFUL")
        print("=" * 45)

    finally:
        con.close()


# ==================================================
# 4. EXECUTION
# ==================================================

if __name__ == "__main__":
    main()
