
import pandas as pd
import os

# Dataset path
file_path = os.path.join(
    "data", "raw", "focus_sample_100000_data.csv"
)

print("=" * 60)
print("FINOPSFLOW - DATASET INSPECTION")
print("=" * 60)

# Load dataset
df = pd.read_csv(file_path, low_memory=False)

# 1. Dataset dimensions
print("\n1. DATASET DIMENSIONS")
print("Total Rows:", df.shape[0])
print("Total Columns:", df.shape[1])

# 2. Column names
print("\n2. COLUMN NAMES")
for column in df.columns:
    print(column)

# 3. Data types
print("\n3. DATA TYPES")
print(df.dtypes)

# 4. Missing values
print("\n4. MISSING VALUES")
print(df.isnull().sum())

# 5. Duplicate records
print("\n5. DUPLICATE RECORDS")
print("Total Duplicates:", df.duplicated().sum())

# 6. Dataset preview
print("\n6. FIRST FIVE RECORDS")
print(df.head())

# 7. Basic statistics
print("\n7. NUMERICAL SUMMARY")
print(df.describe())

# Save inspection report
os.makedirs("docs", exist_ok=True)

with open("docs/dataset_inspection.txt", "w", encoding="utf-8") as file:
    file.write("FINOPSFLOW DATASET INSPECTION REPORT\n")
    file.write("=" * 50 + "\n")
    file.write(f"Total Rows: {df.shape[0]}\n")
    file.write(f"Total Columns: {df.shape[1]}\n")
    file.write(f"Duplicate Records: {df.duplicated().sum()}\n\n")
    file.write("COLUMN DATA TYPES:\n")
    file.write(df.dtypes.to_string())
    file.write("\n\nMISSING VALUES:\n")
    file.write(df.isnull().sum().to_string())
    file.write("\n")

print("\nInspection report saved in docs/dataset_inspection.txt")
print("\nDATASET INSPECTION COMPLETED!")
