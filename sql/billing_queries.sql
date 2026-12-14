
-- 1. Total number of billing records
SELECT COUNT(*) FROM billing;

-- 2. Total cloud cost by provider
SELECT
    ProviderName,
    ROUND(SUM(BilledCost), 2) AS total_cost
FROM billing
GROUP BY ProviderName
ORDER BY total_cost DESC;

-- 3. Top 10 expensive services
SELECT
    ServiceName,
    ROUND(SUM(BilledCost), 2) AS total_cost
FROM billing
GROUP BY ServiceName
ORDER BY total_cost DESC
LIMIT 10;

-- 4. Total cost by sub-account
SELECT
    SubAccountName,
    ROUND(SUM(BilledCost), 2) AS total_cost
FROM billing
GROUP BY SubAccountName
ORDER BY total_cost DESC
LIMIT 10;

-- 5. Cost by charge category
SELECT
    UPPER(ChargeCategory) AS category,
    ROUND(SUM(BilledCost), 2) AS total_cost
FROM billing
GROUP BY UPPER(ChargeCategory)
ORDER BY total_cost DESC;

-- 6. Compare source CSV with DuckDB table
SELECT
    'DuckDB Table' AS data_source,
    COUNT(*) AS total_records,
    ROUND(SUM(BilledCost), 6) AS total_billed_cost
FROM billing

UNION ALL

SELECT
    'Source CSV' AS data_source,
    COUNT(*) AS total_records,
    ROUND(SUM(BilledCost), 6) AS total_billed_cost
FROM read_csv_auto('data/billing.csv', header=true);
