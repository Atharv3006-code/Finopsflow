
-- =====================================================
-- FINOPSFLOW - DAY 3 COST ANALYSIS
-- Assigned to: Vishnu
-- Dataset: 100,000 Billing Records
-- =====================================================


-- QUERY 1: Provider-wise Cost Analysis
SELECT
    ProviderName,
    ROUND(SUM(BilledCost), 6) AS total_cost
FROM billing
GROUP BY ProviderName
ORDER BY total_cost DESC;


-- QUERY 2: Service-wise Cost Analysis
SELECT
    ServiceName,
    ROUND(SUM(BilledCost), 6) AS total_cost
FROM billing
GROUP BY ServiceName
ORDER BY total_cost DESC;


-- QUERY 3: Top 10 Highest-Cost Services
SELECT
    ServiceName,
    ROUND(SUM(BilledCost), 6) AS total_cost
FROM billing
GROUP BY ServiceName
ORDER BY total_cost DESC
LIMIT 10;


-- QUERY 4: Region-wise Cost Analysis
SELECT
    RegionName,
    ROUND(SUM(BilledCost), 6) AS total_cost
FROM billing
GROUP BY RegionName
ORDER BY total_cost DESC;


-- QUERY 5: Highest-Spending Provider
SELECT
    ProviderName,
    ROUND(SUM(BilledCost), 6) AS total_cost
FROM billing
GROUP BY ProviderName
ORDER BY total_cost DESC
LIMIT 1;


-- QUERY 6: Provider-wise Service Cost Analysis
SELECT
    ProviderName,
    ServiceName,
    ROUND(SUM(BilledCost), 6) AS total_cost
FROM billing
GROUP BY ProviderName, ServiceName
ORDER BY total_cost DESC;


-- QUERY 7: Region-wise Provider Cost Analysis
SELECT
    RegionName,
    ProviderName,
    ROUND(SUM(BilledCost), 6) AS total_cost
FROM billing
GROUP BY RegionName, ProviderName
ORDER BY total_cost DESC;


-- QUERY 8: Total Billing Expenditure
SELECT
    ROUND(SUM(BilledCost), 6) AS total_expenditure
FROM billing;


-- QUERY 9: Number of Services
SELECT
    COUNT(DISTINCT ServiceName) AS total_services
FROM billing;


-- QUERY 10: Number of Regions
SELECT
    COUNT(DISTINCT RegionName) AS total_regions
FROM billing;
