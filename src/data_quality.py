
import duckdb
from pathlib import Path
from datetime import datetime

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_FILE = BASE_DIR / "database" / "finopsflow.duckdb"
REPORT_FILE = BASE_DIR / "docs" / "data_quality_report.md"

DATE_FORMAT = "%d-%m-%Y %H:%M"


def main():

    if not DATABASE_FILE.is_file():
        raise FileNotFoundError(
            f"DuckDB database not found: {DATABASE_FILE}"
        )

    con = duckdb.connect(str(DATABASE_FILE), read_only=True)

    try:
        print("Starting billing data quality checks...")

        # Dataset overview
        total_rows = con.execute(
            "SELECT COUNT(*) FROM billing"
        ).fetchone()[0]

        schema = con.execute(
            "DESCRIBE billing"
        ).fetchall()

        total_columns = len(schema)

        # 1. Missing value checks
        missing_results = []

        for column_name, column_type, *_ in schema:

            col = '"' + column_name.replace('"', '""') + '"'

            if "VARCHAR" in column_type.upper():
                condition = (
                    f"{col} IS NULL OR TRIM({col}) = ''"
                )
            else:
                condition = f"{col} IS NULL"

            count = con.execute(
                f"""
                SELECT COUNT(*)
                FROM billing
                WHERE {condition}
                """
            ).fetchone()[0]

            percentage = (
                (count / total_rows) * 100
                if total_rows else 0
            )

            missing_results.append({
                "column": column_name,
                "count": count,
                "percentage": percentage
            })

        # 2. Duplicate record checks
        distinct_rows = con.execute(
            """
            SELECT COUNT(*)
            FROM (
                SELECT DISTINCT * FROM billing
            )
            """
        ).fetchone()[0]

        duplicate_rows = total_rows - distinct_rows

        # 3. Invalid numeric value checks
        numeric_results = []

        for column_name, column_type, *_ in schema:

            if column_type.upper() in (
                "DOUBLE", "FLOAT", "REAL"
            ):

                col = '"' + column_name.replace('"', '""') + '"'

                invalid_count = con.execute(
                    f"""
                    SELECT COUNT(*)
                    FROM billing
                    WHERE {col} IS NOT NULL
                    AND NOT isfinite({col})
                    """
                ).fetchone()[0]

                numeric_results.append(
                    (column_name, invalid_count)
                )

        # 4. Invalid date checks
        date_columns = [
            "BillingPeriodStart",
            "BillingPeriodEnd",
            "ChargePeriodStart",
            "ChargePeriodEnd"
        ]

        date_results = []

        for column_name in date_columns:

            col = '"' + column_name + '"'

            invalid_count = con.execute(
                f"""
                SELECT COUNT(*)
                FROM billing
                WHERE {col} IS NOT NULL
                AND TRIM({col}) != ''
                AND TRY_STRPTIME(
                    TRIM({col}), '{DATE_FORMAT}'
                ) IS NULL
                """
            ).fetchone()[0]

            date_results.append(
                (column_name, invalid_count)
            )

        # 5. Invalid date range checks
        date_pairs = [
            ("BillingPeriodStart", "BillingPeriodEnd"),
            ("ChargePeriodStart", "ChargePeriodEnd")
        ]

        range_results = []

        for start_col, end_col in date_pairs:

            invalid_count = con.execute(
                f"""
                SELECT COUNT(*)
                FROM billing
                WHERE TRY_STRPTIME(
                    TRIM("{start_col}"), '{DATE_FORMAT}'
                ) IS NOT NULL

                AND TRY_STRPTIME(
                    TRIM("{end_col}"), '{DATE_FORMAT}'
                ) IS NOT NULL

                AND TRY_STRPTIME(
                    TRIM("{end_col}"), '{DATE_FORMAT}'
                )
                <
                TRY_STRPTIME(
                    TRIM("{start_col}"), '{DATE_FORMAT}'
                )
                """
            ).fetchone()[0]

            range_results.append(
                (f"{start_col} vs {end_col}", invalid_count)
            )

        # 6. Generate data quality report
        REPORT_FILE.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        report = [
            "# FinOpsFlow - Billing Data Quality Report",
            "",
            f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            "## Dataset Overview",
            "",
            f"- Total records: {total_rows:,}",
            f"- Total columns: {total_columns}",
            "",
            "## 1. Missing Values",
            "",
            "| Column | Missing Values | Percentage |",
            "|---|---:|---:|"
        ]

        for item in missing_results:

            report.append(
                f"| {item['column']} | {item['count']} | "
                f"{item['percentage']:.2f}% |"
            )

        report.extend([
            "",
            "## 2. Duplicate Records",
            "",
            f"- Duplicate rows: **{duplicate_rows:,}**",
            "",
            "## 3. Invalid Numeric Values",
            "",
            "| Column | Invalid Values |",
            "|---|---:|"
        ])

        for column, count in numeric_results:
            report.append(f"| {column} | {count} |")

        report.extend([
            "",
            "## 4. Invalid Date Values",
            "",
            "| Column | Invalid Values |",
            "|---|---:|"
        ])

        for column, count in date_results:
            report.append(f"| {column} | {count} |")

        report.extend([
            "",
            "## 5. Invalid Date Ranges",
            "",
            "| Date Comparison | Invalid Records |",
            "|---|---:|"
        ])

        for comparison, count in range_results:
            report.append(f"| {comparison} | {count} |")

        # Summary totals
        total_missing = sum(
            item["count"] for item in missing_results
        )

        total_invalid_numeric = sum(
            count for _, count in numeric_results
        )

        total_invalid_dates = sum(
            count for _, count in date_results
        )

        total_invalid_ranges = sum(
            count for _, count in range_results
        )

        report.extend([
            "",
            "## 6. Quality Summary",
            "",
            f"- Total missing-value occurrences: {total_missing:,}",
            f"- Duplicate rows: {duplicate_rows:,}",
            f"- Invalid numeric occurrences: {total_invalid_numeric:,}",
            f"- Invalid date occurrences: {total_invalid_dates:,}",
            f"- Invalid date-range records: {total_invalid_ranges:,}",
            "",
            "Note: Missing-value counts represent occurrences "
            "across columns, not unique records.",
            "",
            "Negative costs and quantities are not automatically "
            "classified as invalid because billing adjustments "
            "may legitimately contain negative values.",
            "",
            "Date format used: DD-MM-YYYY HH:MM."
        ])

        REPORT_FILE.write_text(
            "\n".join(report),
            encoding="utf-8"
        )

        # Display results
        print("\nDATA QUALITY RESULTS")
        print("-------------------------")
        print("Total records:", total_rows)
        print("Total columns:", total_columns)
        print("Duplicate rows:", duplicate_rows)
        print("Missing-value occurrences:", total_missing)
        print(
            "Invalid numeric occurrences:",
            total_invalid_numeric
        )
        print(
            "Invalid date occurrences:",
            total_invalid_dates
        )
        print(
            "Invalid date-range records:",
            total_invalid_ranges
        )

        print("\nData quality report generated successfully!")
        print(f"Report location: {REPORT_FILE}")

    finally:
        con.close()


if __name__ == "__main__":
    main()
