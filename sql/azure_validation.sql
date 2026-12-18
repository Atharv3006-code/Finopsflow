<<<<<<< HEAD

-- ============================================================
-- FinOpsFlow: Azure Billing Validation
-- Assigned to: Vishnu
-- Dataset: Approved FOCUS 100,000 Records
-- Table: azure_billing
-- ============================================================


-- 1. ROW COUNT
SELECT
    COUNT(*) AS azure_row_count
FROM azure_billing;


-- 2. COLUMN COUNT
SELECT
    COUNT(*) AS azure_column_count
FROM information_schema.columns
WHERE table_name = 'azure_billing';


-- 3. PROVIDER VALIDATION
-- Confirm only Microsoft/Azure records are present.

SELECT
    ProviderName,
    COUNT(*) AS records
FROM azure_billing
GROUP BY ProviderName;


-- 4. TOTAL AZURE BILLED COST

SELECT
    ROUND(SUM(BilledCost), 6) AS azure_total_billed_cost
FROM azure_billing;


-- 5. SERVICE-WISE AZURE EXPENDITURE

SELECT
    ServiceName,
    ROUND(SUM(BilledCost), 6) AS total_billed_cost
FROM azure_billing
GROUP BY ServiceName
ORDER BY total_billed_cost DESC;


-- 6. NULL CHECKS FOR IMPORTANT COLUMNS

SELECT
    COUNT(*) - COUNT(ProviderName) AS provider_nulls,
    COUNT(*) - COUNT(ServiceName) AS service_nulls,
    COUNT(*) - COUNT(BilledCost) AS billedcost_nulls,
    COUNT(*) - COUNT(BillingCurrency) AS currency_nulls
FROM azure_billing;


-- 7. EXACT DUPLICATE ROW DETECTION
-- Uses complete-row comparison instead of hash-based screening.

SELECT
    (SELECT COUNT(*) FROM azure_billing)
    -
    (SELECT COUNT(*) FROM (
        SELECT DISTINCT *
        FROM azure_billing
    ) AS unique_rows)
    AS exact_duplicate_rows;


-- 8. CURRENCY DISTRIBUTION
-- Check currency before interpreting total expenditure.

SELECT
    BillingCurrency,
    COUNT(*) AS record_count,
    ROUND(SUM(BilledCost), 6) AS total_billed_cost
FROM azure_billing
GROUP BY BillingCurrency
ORDER BY record_count DESC;


-- ============================================================
-- END OF AZURE BILLING VALIDATION
-- ============================================================
=======
-- FinOpsFlow: Azure-only validation queries.
-- Run after scripts/azure_billing_pipeline.py.
-- These queries target only azure_billing, never the shared billing table.

-- 1. Row and column counts
SELECT COUNT(*) AS azure_row_count FROM azure_billing;
SELECT COUNT(*) AS azure_column_count
FROM information_schema.columns
WHERE table_name = 'azure_billing';

-- 2. Provider distribution (should be Microsoft only)
SELECT ProviderName, COUNT(*) AS rows
FROM azure_billing
GROUP BY ProviderName;

-- 3. Full-row duplicate groups
SELECT COUNT(*) AS duplicate_groups
FROM (
    SELECT *, COUNT(*) AS occurrences
    FROM azure_billing
    GROUP BY ALL
    HAVING COUNT(*) > 1
);

-- 4. NULL checks: inspect all columns using the generated JSON report.
-- Example for common FOCUS fields:
SELECT
    COUNT(*) FILTER (WHERE ProviderName IS NULL) AS null_provider,
    COUNT(*) FILTER (WHERE BilledCost IS NULL) AS null_billed_cost,
    COUNT(*) FILTER (WHERE BillingCurrency IS NULL) AS null_currency,
    COUNT(*) FILTER (WHERE ServiceName IS NULL) AS null_service
FROM azure_billing;

-- 5. Billing totals by currency
SELECT BillingCurrency, SUM(TRY_CAST(BilledCost AS DOUBLE)) AS billed_cost
FROM azure_billing
GROUP BY BillingCurrency
ORDER BY BillingCurrency;

-- 6. Top services by billed cost
SELECT ServiceName,
       SUM(TRY_CAST(BilledCost AS DOUBLE)) AS billed_cost,
       COUNT(*) AS record_count
FROM azure_billing
GROUP BY ServiceName
ORDER BY billed_cost DESC
LIMIT 10;

-- 7. Date range (if ChargePeriodStart/End exist in this dataset)
SELECT MIN(ChargePeriodStart) AS first_charge_period,
       MAX(ChargePeriodEnd) AS last_charge_period
FROM azure_billing;
>>>>>>> 555a5f0 (Add Azure billing pipeline and validation)
