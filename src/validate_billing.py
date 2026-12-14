
import pandas as pd
from pathlib import Path

df = pd.read_csv(DATASET_PATH, low_memory=False)
BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_PATH =BASE_DIR / "data" / "billing.csv"
df = pd.read_csv(DATASET_PATH, low_memory=False)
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
        df = pd.read_csv(DATASET_PATH)
        print("Dataset accessible: PASS")
    except Exception as error:
        print("ERROR reading dataset:", error)
        return

    rows, columns = df.shape

    print("\nTotal Records:", rows)
    print("Expected Records:", EXPECTED_ROWS)
    print("Record Validation:", "PASS" if rows == EXPECTED_ROWS else "FAIL")

    print("\nTotal Columns:", columns)
    print("Expected Columns:", EXPECTED_COLUMNS)
    print("Schema Validation:", "PASS" if columns == EXPECTED_COLUMNS else "FAIL")

    print("\n========== MISSING VALUES ==========")
    missing = df.isnull().sum()
    print(missing[missing > 0] if missing.sum() else "No missing values found.")
    print("Total missing values:", missing.sum())

    print("\n========== DUPLICATE CHECK ==========")
    duplicates = df.duplicated().sum()
    print("Duplicate Records:", duplicates)
    record_status = rows == EXPECTED_ROWS
    column_status = columns == EXPECTED_COLUMNS
    duplicate_status = duplicates == 0
    overall_status = record_status and column_status and duplicate_status

    print("\n========== VALIDATION SUMMARY ==========")
    print("File Check: PASS")
    print("Record Count:", "PASS" if record_status else"FAIL")
    print("Column Count:", "PASS" if column_status else "FAIL")
    print("Missing Values:", missing.sum())
    print("Duplicate Check:", "Pass" if duplicate_status else "FAIL")
    print("Overall Validation:","PASS"if overall_status else "FAIL")

    print("\n========== VALIDATION COMPLETED ==========")


if __name__ == "__main__":
    validate_billing()
