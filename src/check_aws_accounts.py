
import duckdb
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATABASE_PATH = PROJECT_ROOT / "database" / "finopsflow.duckdb"

con = duckdb.connect(str(DATABASE_PATH), read_only=True)

print("\n--- ACCOUNT-WISE SUMMARY ---")

result = con.execute("""
    SELECT
        AwsUsageAccountId,
        COUNT(*) AS Records,
        ROUND(SUM(BilledCost), 6) AS TotalCost
    FROM aws_focus_staging
    GROUP BY AwsUsageAccountId
    ORDER BY AwsUsageAccountId
""").fetchdf()

print(result.to_string(index=False))
print("\n--- BILLED COST VS EFFECTIVE COST ---")

result = con.execute("""
    SELECT
        COUNT(*) AS TotalRecords,
        COUNT(*) FILTER (
            WHERE BilledCost = EffectiveCost
        ) AS MatchingRecords,
        COUNT(*) FILTER (
            WHERE BilledCost != EffectiveCost
        ) AS MismatchedRecords
    FROM aws_focus_staging
""").fetchdf()

print(result.to_string(index=False))
print("\n--- ROW-LEVEL SOURCE COST VALIDATION ---")

result = con.execute("""
    SELECT
        COUNT(*) AS ComparedRecords,
        COUNT(*) FILTER (
            WHERE source."lineItem/UnblendedCost"
                  = normalized.BilledCost
        ) AS MatchingCosts,
        COUNT(*) FILTER (
            WHERE source."lineItem/UnblendedCost"
                  != normalized.BilledCost
        ) AS MismatchedCosts
    FROM aws_billing AS source
    JOIN aws_focus_staging AS normalized
      ON source."lineItem/ResourceId" = normalized.ResourceId
""").fetchdf()

print(result.to_string(index=False))
print("\n--- RESOURCE ID UNIQUENESS CHECK ---")

result = con.execute("""
    SELECT
        (SELECT COUNT(*) FROM aws_billing)
            AS SourceRecords,
        (SELECT COUNT(DISTINCT "lineItem/ResourceId")
         FROM aws_billing) AS UniqueSourceResources,
        (SELECT COUNT(*) FROM aws_focus_staging)
            AS NormalizedRecords,
        (SELECT COUNT(DISTINCT ResourceId)
         FROM aws_focus_staging) AS UniqueNormalizedResources
""").fetchdf()

print(result.to_string(index=False))

con.close()
