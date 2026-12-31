
from pathlib import Path
import duckdb
import json

# ==================================================
# 1. CONFIGURATION
# ==================================================

ROOT = Path(__file__).resolve().parents[1]

DB_PATH = ROOT / "database" / "finopsflow.duckdb"

EXPECTED_ROWS = 1_000_000
TABLE_NAME = "azure_focus_normalized"

REQUIRED_COLUMNS = [
    "BillingAccountId",
    "SubAccountId",
    "ProviderName",
    "ServiceName",
    "ResourceId",
    "RegionId",
    "ConsumedQuantity",
    "ConsumedUnit",
    "BillingCurrency",
    "EffectiveCost",
    "ChargePeriodStart",
    "ChargePeriodEnd",
]

# ==================================================
# 2. VALIDATION
# ==================================================

def main():

    print("\n======================================")
    print(" AZURE FOCUS VALIDATION")
    print("======================================")

    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found: {DB_PATH}"
        )

    con = duckdb.connect(
        str(DB_PATH),
        read_only=True
    )

    try:

        # ------------------------------------------
        # TABLE CHECK
        # ------------------------------------------

        tables = {
            row[0]
            for row in con.execute(
                "SHOW TABLES"
            ).fetchall()
        }

        if TABLE_NAME not in tables:
            raise ValueError(
                f"Table '{TABLE_NAME}' not found. "
                f"Available tables: {sorted(tables)}"
            )

        relation = f'"{TABLE_NAME}"'

        print("\nUsing table:", TABLE_NAME)

        # ------------------------------------------
        # SCHEMA CHECK
        # ------------------------------------------

        schema = con.execute(
            f"DESCRIBE {relation}"
        ).fetchall()

        columns = [row[0] for row in schema]

        column_types = {
            row[0]: row[1]
            for row in schema
        }

        missing_columns = [
            col for col in REQUIRED_COLUMNS
            if col not in columns
        ]

        print("\n--- SCHEMA VALIDATION ---")
        print("Total columns:", len(columns))
        print("Actual columns:", columns)
        print("Missing columns:", missing_columns)

        schema_status = len(missing_columns) == 0

        # ------------------------------------------
        # ROW COUNT
        # ------------------------------------------

        row_count = con.execute(
            f"SELECT COUNT(*) FROM {relation}"
        ).fetchone()[0]

        print("\n--- ROW COUNT ---")
        print("Total records:", row_count)

        row_status = row_count == EXPECTED_ROWS

        # ------------------------------------------
        # NULL VALIDATION
        # ------------------------------------------

        print("\n--- NULL VALIDATION ---")

        null_results = {}

        for col in REQUIRED_COLUMNS:

            if col in columns:

                safe_col = '"' + col.replace('"', '""') + '"'

                count = con.execute(
                    f"""
                    SELECT COUNT(*)
                    FROM {relation}
                    WHERE {safe_col} IS NULL
                    """
                ).fetchone()[0]

                null_results[col] = count

                print(f"{col}: {count}")

        total_nulls = sum(null_results.values())

        null_status = total_nulls == 0

        # ------------------------------------------
        # DUPLICATE VALIDATION
        # ------------------------------------------

        print("\n--- DUPLICATE VALIDATION ---")

        quoted_columns = ", ".join(
            '"' + col.replace('"', '""') + '"'
            for col in columns
        )

        duplicate_count = con.execute(
            f"""
            SELECT COALESCE(SUM(group_count - 1), 0)
            FROM (
                SELECT COUNT(*) AS group_count
                FROM {relation}
                GROUP BY {quoted_columns}
            ) AS duplicate_groups
            """
        ).fetchone()[0]

        print("Duplicate records:", duplicate_count)

        duplicate_status = duplicate_count == 0

        # ------------------------------------------
        # PROVIDER VALIDATION
        # ------------------------------------------

        print("\n--- PROVIDER VALIDATION ---")

        provider_results = []

        if "ProviderName" in columns:

            provider_results = con.execute(
                f"""
                SELECT ProviderName, COUNT(*)
                FROM {relation}
                GROUP BY ProviderName
                ORDER BY ProviderName
                """
            ).fetchall()

            for provider, count in provider_results:
                print(f"{provider}: {count}")

        provider_status = (
            len(provider_results) == 1
            and provider_results[0][0] == "Microsoft"
            and provider_results[0][1] == row_count
        )

        # ------------------------------------------
        # NUMERIC VALIDATION
        # ------------------------------------------

        print("\n--- NUMERIC VALIDATION ---")

        numeric_results = {}

        for col in ["EffectiveCost", "ConsumedQuantity"]:

            if col in columns:

                safe_col = '"' + col + '"'

                invalid_count = con.execute(
                    f"""
                    SELECT COUNT(*)
                    FROM {relation}
                    WHERE TRY_CAST(
                        {safe_col} AS DOUBLE
                    ) IS NULL
                    """
                ).fetchone()[0]

                numeric_results[col] = invalid_count

                print(
                    f"Invalid {col} values: {invalid_count}"
                )

        numeric_status = (
            len(numeric_results) == 2
            and all(v == 0 for v in numeric_results.values())
        )

        # ------------------------------------------
        # DATE VALIDATION
        # ------------------------------------------

        print("\n--- DATE VALIDATION ---")

        date_check = None

        if all(
            col in columns
            for col in [
                "ChargePeriodStart",
                "ChargePeriodEnd"
            ]
        ):

            date_check = con.execute(
                f"""
                SELECT COUNT(*)
                FROM {relation}
                WHERE
                    TRY_CAST(
                        ChargePeriodStart AS TIMESTAMP
                    ) IS NULL

                    OR TRY_CAST(
                        ChargePeriodEnd AS TIMESTAMP
                    ) IS NULL

                    OR TRY_CAST(
                        ChargePeriodStart AS TIMESTAMP
                    ) >= TRY_CAST(
                        ChargePeriodEnd AS TIMESTAMP
                    )
                """
            ).fetchone()[0]

            print("Invalid date records:", date_check)

        date_status = (
            date_check is not None
            and date_check == 0
        )

        # ------------------------------------------
        # REGION VALIDATION
        # ------------------------------------------

        print("\n--- REGION VALIDATION ---")

        region_results = []

        if "RegionId" in columns:

            region_results = con.execute(
                f"""
                SELECT RegionId, COUNT(*)
                FROM {relation}
                GROUP BY RegionId
                ORDER BY COUNT(*) DESC
                LIMIT 20
                """
            ).fetchall()

            for region, count in region_results:
                print(f"{region}: {count}")

        region_status = (
            "RegionId" in columns
            and len(region_results) > 0
        )

        # ------------------------------------------
        # COST SUMMARY
        # ------------------------------------------

        print("\n--- EFFECTIVE COST SUMMARY ---")

        cost_summary = None

        if "EffectiveCost" in columns:

            cost_summary = con.execute(
                f"""
                SELECT
                    SUM(TRY_CAST(EffectiveCost AS DOUBLE)),
                    AVG(TRY_CAST(EffectiveCost AS DOUBLE)),
                    MIN(TRY_CAST(EffectiveCost AS DOUBLE)),
                    MAX(TRY_CAST(EffectiveCost AS DOUBLE)),
                    COUNT(*) FILTER (
                        WHERE TRY_CAST(
                            EffectiveCost AS DOUBLE
                        ) < 0
                    )
                FROM {relation}
                """
            ).fetchone()

            print("Total cost:", cost_summary[0])
            print("Average cost:", cost_summary[1])
            print("Minimum cost:", cost_summary[2])
            print("Maximum cost:", cost_summary[3])
            print("Negative cost records:", cost_summary[4])

        # ------------------------------------------
        # FINAL STATUS
        # ------------------------------------------

        checks = {
            "row_count": row_status,
            "schema": schema_status,
            "null_validation": null_status,
            "duplicate_validation": duplicate_status,
            "provider_validation": provider_status,
            "numeric_validation": numeric_status,
            "date_validation": date_status,
            "region_validation": region_status,
        }

        overall_status = (
            "PASS" if all(checks.values()) else "FAIL"
        )

        print("\n======================================")
        print(" FINAL VALIDATION RESULTS")
        print("======================================")

        for name, status in checks.items():

            print(
                f"{name}: {'PASS' if status else 'FAIL'}"
            )

        print("\nOVERALL STATUS:", overall_status)

        # ------------------------------------------
        # JSON REPORT
        # ------------------------------------------

        results = {
            "dataset": "Azure FOCUS Normalized",
            "source_table": TABLE_NAME,
            "expected_rows": EXPECTED_ROWS,
            "actual_rows": row_count,
            "total_columns": len(columns),
            "columns": columns,
            "column_types": column_types,
            "missing_columns": missing_columns,
            "null_counts": null_results,
            "total_nulls": total_nulls,
            "duplicate_records": duplicate_count,
            "provider_distribution": provider_results,
            "numeric_validation": numeric_results,
            "invalid_date_records": date_check,
            "region_distribution": region_results,
            "cost_summary": cost_summary,
            "validation_checks": checks,
            "overall_status": overall_status,
        }

        report_path = (
            ROOT
            / "docs"
            / "azure_focus_validation_results.json"
        )

        report_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        report_path.write_text(
            json.dumps(
                results,
                indent=4,
                default=str
            ),
            encoding="utf-8"
        )

        print("\nReport saved:", report_path)

    finally:
        con.close()


if __name__ == "__main__":
    main()
