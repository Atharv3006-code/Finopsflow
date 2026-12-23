
from pathlib import Path
import duckdb

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_FILE = BASE_DIR / "database" / "finopsflow.duckdb"


def main():
    if not DATABASE_FILE.exists():
        raise FileNotFoundError(
            f"DuckDB database not found: {DATABASE_FILE}"
        )

    con = duckdb.connect(str(DATABASE_FILE))

    try:
        # Check that AWS source table exists
        tables = [
            row[0]
            for row in con.execute("SHOW TABLES").fetchall()
        ]

        if "aws_billing" not in tables:
            raise ValueError("AWS source table aws_billing not found")

        # Create a separate normalized staging table
        con.execute("""
            CREATE OR REPLACE TABLE aws_focus_staging AS
            SELECT
                CAST("bill/BillingPeriodStartDate" AS TIMESTAMP)
                    AS BillingPeriodStart,

                CAST("bill/BillingPeriodEndDate" AS TIMESTAMP)
                    AS BillingPeriodEnd,

                CASE
                    WHEN "lineItem/LineItemType" = 'Usage'
                    THEN 'Usage'
                    ELSE NULL
                END AS ChargeCategory,

                "lineItem/ProductCode" AS ServiceName,

                "product/region" AS RegionId,

                "lineItem/ResourceId" AS ResourceId,

                CAST("lineItem/UsageAmount" AS DOUBLE)
                    AS ConsumedQuantity,

                CAST("lineItem/UnblendedCost" AS DOUBLE)
                    AS BilledCost,

                CAST("lineItem/UnblendedCost" AS DOUBLE)
                    AS EffectiveCost,

                -- Preserve original AWS fields for traceability
                "lineItem/UsageAccountId" AS AwsUsageAccountId,
                "product/servicecode" AS AwsServiceCode,
                "lineItem/UsageType" AS AwsUsageType,
                "lineItem/Operation" AS AwsOperation,
                "lineItem/UnblendedRate" AS AwsUnblendedRate,
                "lineItem/LineItemType" AS AwsLineItemType,

                'Synthetic usage-only data; cost mapping is provisional'
                    AS NormalizationNote

            FROM aws_billing
        """)

        # Record count
        source_count = con.execute("""
            SELECT COUNT(*) FROM aws_billing
        """).fetchone()[0]

        normalized_count = con.execute("""
            SELECT COUNT(*) FROM aws_focus_staging
        """).fetchone()[0]

        # Cost comparison
        source_cost = con.execute("""
            SELECT ROUND(
                SUM("lineItem/UnblendedCost"), 6
            )
            FROM aws_billing
        """).fetchone()[0]

        normalized_cost = con.execute("""
            SELECT ROUND(SUM(BilledCost), 6)
            FROM aws_focus_staging
        """).fetchone()[0]

        # Display results
        print("\n===== AWS FOCUS NORMALIZATION =====")
        print(f"Source records       : {source_count}")
        print(f"Normalized records   : {normalized_count}")
        print(f"Source AWS cost      : {source_cost}")
        print(f"Normalized billed cost: {normalized_cost}")
        print(f"Record count matches : {source_count == normalized_count}")
        print(f"Cost matches         : {source_cost == normalized_cost}")

        print("\n--- NORMALIZED TABLE SCHEMA ---")
        for column in con.execute(
            "DESCRIBE aws_focus_staging"
        ).fetchall():
            print(f"{column[0]} : {column[1]}")

        print("\n--- SAMPLE NORMALIZED RECORDS ---")
        print(
            con.execute("""
                SELECT *
                FROM aws_focus_staging
                LIMIT 5
            """).fetchdf().to_string(index=False)
        )

        print("\nAWS normalization staging completed.")

    finally:
        con.close()


if __name__ == "__main__":
    main()
