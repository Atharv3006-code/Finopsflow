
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

--Test the 10 service-wise results
SELECT
    ServiceName,
    SUM(BilledCost) AS total_expenditure
FROM billing
GROUP BY ServiceName
ORDER BY total_expenditure DESC
LIMIT 10;
---Test the 10 subaccount results
SELECT
    SubAccountName,
    SUM(BilledCost) AS total_expenditure
FROM billing
GROUP BY SubAccountName
ORDER BY total_expenditure DESC
LIMIT 10;
----Test provider-wise expenditure
SELECT
    ProviderName,
    SUM(BilledCost) AS total_expenditure
FROM billing
GROUP BY ProviderName
ORDER BY total_expenditure DESC;
---Test charge-category expenditur
SELECT
    ChargeCategory,
    SUM(BilledCost) AS total_expenditure
FROM billing
GROUP BY ChargeCategory
ORDER BY total_expenditure DESC;
---: Test NULL values
SELECT
    COUNT(*) - COUNT(BilledCost) AS billedcost_nulls,
    COUNT(*) - COUNT(ProviderName) AS provider_nulls,
    COUNT(*) - COUNT(ServiceName) AS service_nulls,
    COUNT(*) - COUNT(SubAccountName) AS subaccount_nulls,
    COUNT(*) - COUNT(ChargeCategory) AS category_nulls,
    
FROM billing;







SELECT BillingCurrency, COUNT(*)
FROM billing
GROUP BY BillingCurrency;

