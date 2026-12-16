
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_PATH = BASE_DIR / "data" / "raw" / "focus_sample_100000_data.csv"

EXPECTED_ROWS = 100000
EXPECTED_COLUMNS = 44


def validate_billing():
    print("\n========== BILLING DATA VALIDATION ==========\n")

    if not DATASET_PATH.is_file():
        print("ERROR: Dataset file not found!")
        print(DATASET_PATH)
        return

    print("Dataset exists: PASS")

    try:
       df = pd.read_csv(
    DATASET_PATH,
    low_memory=False,
    dtype={
        "Id": "string",
        "BillingAccountId": "string",
        "SubAccountId": "string",
        "ResourceId": "string",
        "SkuId": "string",
        "SkuPriceId": "string"
    }
)
       print("Dataset accessible: PASS")
    except Exception as error:
        print("ERROR reading dataset:", error)
        return
 
    rows, columns = df.shape

    print("\nTotal Records:", rows)
    print("Expected Records:", EXPECTED_ROWS)
    record_status = rows == EXPECTED_ROWS
    print("Record Validation:", "PASS" if record_status else "FAIL")

    print("\nTotal Columns:", columns)
    print("Expected Columns:", EXPECTED_COLUMNS)
    column_status = columns == EXPECTED_COLUMNS
    print("Schema Validation:", "PASS" if column_status else "FAIL")

    print("\n========== MISSING VALUES ==========")
    missing = df.isnull().sum()
    missing_total = int(missing.sum())

    print(missing[missing > 0] if missing_total else "No missing values found.")
    print("Total missing values:", missing_total)

    print("\n========== DUPLICATE CHECK ==========")
    duplicates = int(df.duplicated().sum())
    print("Duplicate Records:", duplicates)
    duplicate_status = duplicates == 0

    overall_status = record_status and column_status and duplicate_status

    print("\n========== VALIDATION SUMMARY ==========")
    print("File Check: PASS")
    print("Record Count:", "PASS" if record_status else "FAIL")
    print("Column Count:", "PASS" if column_status else "FAIL")
    print("Missing Values:", missing_total, "(reported, not automatically treated as failure)")
    print("Duplicate Check:", "PASS" if duplicate_status else "FAIL")
    print("Overall Validation:", "PASS" if overall_status else "FAIL")

    print("\n========== VALIDATION COMPLETED ==========")


if __name__ == "__main__":
    validate_billing()
