
from pathlib import Path
import pandas as pd

# Define project and dataset paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_PATH = BASE_DIR / "data" / "raw" / "focus_sample_100000_data.csv"


def validate_billing():
    # Check whether the dataset exists
    if not DATASET_PATH.exists():
        print("FAIL: Billing dataset not found.")
        return

    try:
        # Load billing dataset
        df = pd.read_csv(DATASET_PATH, low_memory=False)

        # Dataset validation
        checks = {
            "Dataset Exists": True,
            "Dataset Accessible": True,
            "100000 Records": len(df) == 100000,
            "44 Columns": len(df.columns) == 44,
            "No Duplicate Records": not df.duplicated().any()
        }

        # Display validation results
        print("\nBilling Dataset Validation Report")
        print("---------------------------------")

        for check, result in checks.items():
            print(f"{check}: {'PASS' if result else 'FAIL'}")

        # Overall validation result
        overall_status = all(checks.values())

        print("---------------------------------")
        print(
            f"Overall Status: "
            f"{'PASS' if overall_status else 'FAIL'}"
        )

        # Missing value summary
        print("\nMissing Values Summary:")
        print(df.isnull().sum())

        print("\nTotal Missing Values:", df.isnull().sum().sum())
        print("Total Duplicate Records:", df.duplicated().sum())

    except Exception as error:
        print("FAIL: Error while validating dataset:", error)


if __name__ == "__main__":
    validate_billing()
