
-- =============================================================================
-- azure_large_dataset_validation.sql
-- FinOpsFlow - Azure Billing Dataset Validation
--
-- Dataset: 1 Million Synthetic Azure Billing Records
-- Database: azure_billing.duckdb
-- Table: azure_billing
-- Format: DuckDB SQL
--
-- NOTE: This is SYNTHETIC MOCK DATA, not real Azure customer billing data.
--
-- Queries: Q01 - Q15
-- =============================================================================


-- [Q01] Total row count
SELECT
    COUNT(*) AS total_rows
FROM azure_billing;


-- [Q02] Total column count
SELECT
    COUNT(*) AS total_columns
FROM information_schema.columns
WHERE table_schema = 'main'
  AND table_name = 'azure_billing';


-- [Q03] NULL value checks
SELECT
    SUM(CASE WHEN BillingAccountId IS NULL THEN 1 ELSE 0 END) AS null_BillingAccountId,
    SUM(CASE WHEN SubAccountId IS NULL THEN 1 ELSE 0 END) AS null_SubAccountId,
    SUM(CASE WHEN ProviderName IS NULL THEN 1 ELSE 0 END) AS null_ProviderName,
    SUM(CASE WHEN ServiceName IS NULL THEN 1 ELSE 0 END) AS null_ServiceName,
    SUM(CASE WHEN ResourceId IS NULL THEN 1 ELSE 0 END) AS null_ResourceId,
    SUM(CASE WHEN Region IS NULL THEN 1 ELSE 0 END) AS null_Region,
    SUM(CASE WHEN UsageQuantity IS NULL THEN 1 ELSE 0 END) AS null_UsageQuantity,
    SUM(CASE WHEN UsageUnit IS NULL THEN 1 ELSE 0 END) AS null_UsageUnit,
    SUM(CASE WHEN BillingCurrency IS NULL THEN 1 ELSE 0 END) AS null_BillingCurrency,
    SUM(CASE WHEN BilledCost IS NULL THEN 1 ELSE 0 END) AS null_BilledCost,
    SUM(CASE WHEN ChargePeriodStart IS NULL THEN 1 ELSE 0 END) AS null_ChargePeriodStart,
    SUM(CASE WHEN ChargePeriodEnd IS NULL THEN 1 ELSE 0 END) AS null_ChargePeriodEnd
FROM azure_billing;


-- [Q04] Duplicate record check
SELECT
    COUNT(*) AS duplicate_groups,
    COALESCE(SUM(copies - 1), 0) AS extra_duplicate_rows
FROM (
    SELECT COUNT(*) AS copies
    FROM azure_billing
    GROUP BY
        BillingAccountId,
        SubAccountId,
        ProviderName,
        ServiceName,
        ResourceId,
        Region,
        UsageQuantity,
        UsageUnit,
        BillingCurrency,
        BilledCost,
        ChargePeriodStart,
        ChargePeriodEnd
    HAVING COUNT(*) > 1
) AS dup;


-- [Q05] Provider-wise cost analysis
SELECT
    ProviderName,
    COUNT(*) AS row_count,
    ROUND(SUM(BilledCost), 2) AS total_cost_usd,
    ROUND(AVG(BilledCost), 4) AS avg_cost_usd,
    ROUND(MIN(BilledCost), 4) AS min_cost_usd,
    ROUND(MAX(BilledCost), 4) AS max_cost_usd
FROM azure_billing
GROUP BY ProviderName
ORDER BY total_cost_usd DESC;


-- [Q06] Service-wise cost analysis
SELECT
    ServiceName,
    COUNT(*) AS row_count,
    ROUND(SUM(BilledCost), 2) AS total_cost_usd,
    ROUND(AVG(BilledCost), 4) AS avg_cost_usd,
    ROUND(
        100.0 * SUM(BilledCost) /
        SUM(SUM(BilledCost)) OVER (), 2
    ) AS pct_of_total_cost
FROM azure_billing
GROUP BY ServiceName
ORDER BY total_cost_usd DESC;


-- [Q07] Region-wise cost analysis
SELECT
    Region,
    COUNT(*) AS row_count,
    ROUND(SUM(BilledCost), 2) AS total_cost_usd,
    ROUND(AVG(BilledCost), 4) AS avg_cost_usd,
    ROUND(
        100.0 * SUM(BilledCost) /
        SUM(SUM(BilledCost)) OVER (), 2
    ) AS pct_of_total_cost
FROM azure_billing
GROUP BY Region
ORDER BY total_cost_usd DESC;


-- [Q08] Currency-wise cost analysis
SELECT
    BillingCurrency,
    COUNT(*) AS row_count,
    ROUND(SUM(BilledCost), 2) AS total_cost,
    ROUND(AVG(BilledCost), 4) AS avg_cost
FROM azure_billing
GROUP BY BillingCurrency
ORDER BY total_cost DESC;


-- [Q09] Minimum and maximum charge periods
SELECT
    MIN(ChargePeriodStart) AS earliest_charge_period_start,
    MAX(ChargePeriodStart) AS latest_charge_period_start,
    MIN(ChargePeriodEnd) AS earliest_charge_period_end,
    MAX(ChargePeriodEnd) AS latest_charge_period_end
FROM azure_billing;


-- [Q10] Invalid billing period check
SELECT
    COUNT(*) AS invalid_billing_periods
FROM azure_billing
WHERE ChargePeriodEnd <= ChargePeriodStart;


-- [Q11] Negative billing cost and usage checks
SELECT
    SUM(CASE WHEN BilledCost < 0 THEN 1 ELSE 0 END) AS negative_cost_rows,
    SUM(CASE WHEN BilledCost = 0 THEN 1 ELSE 0 END) AS zero_cost_rows,
    SUM(CASE WHEN UsageQuantity <= 0 THEN 1 ELSE 0 END) AS non_positive_usage_rows
FROM azure_billing;


-- [Q12] Confirm DuckDB loaded row count
SELECT
    COUNT(*) AS duckdb_row_count
FROM azure_billing;


-- [Q13] Distinct billing accounts
SELECT
    COUNT(DISTINCT BillingAccountId) AS unique_billing_accounts
FROM azure_billing;


-- [Q14] Distinct subaccounts
SELECT
    COUNT(DISTINCT SubAccountId) AS unique_subaccounts
FROM azure_billing;


-- [Q15] Overall billing cost verification
SELECT
    COUNT(*) AS total_records,
    ROUND(SUM(BilledCost), 2) AS total_billed_cost,
    MIN(BilledCost) AS minimum_cost,
    MAX(BilledCost) AS maximum_cost
FROM azure_billing;




-- 16. Compare total BilledCost between CSV and Parquet

-- 16. Compare total BilledCost between CSV and Parquet

WITH csv_total AS (
    SELECT
        SUM(CAST(BilledCost AS DECIMAL(38,10))) AS total_cost
    FROM read_csv_auto(
        'C:/Users/91960/OneDrive/Desktop/DA/Finopsflow/data/raw/azure_billing_1m.csv',
        header = true
    )
),

parquet_total AS (
    SELECT
        SUM(CAST(BilledCost AS DECIMAL(38,10))) AS total_cost
    FROM read_parquet(
        'C:/Users/91960/OneDrive/Desktop/DA/Finopsflow/data/parquet/azure_billing_1m.parquet'
    )
)

SELECT
    csv_total.total_cost AS csv_total_billed_cost,
    parquet_total.total_cost AS parquet_total_billed_cost,

    ABS(
        csv_total.total_cost - parquet_total.total_cost
    ) AS difference,

    CASE
        WHEN ABS(
            csv_total.total_cost - parquet_total.total_cost
        ) < 0.00000001
        THEN 'PASS'
        ELSE 'FAIL'
    END AS validation_status

FROM csv_total
CROSS JOIN parquet_total;
