-- Azure FOCUS 1.0 normalization validation
-- Run from the repository root in DuckDB.
-- These queries are read-only and do not modify the shared database.
-- Adjust paths only if your local layout differs.

-- Q01: normalized row count
SELECT COUNT(*) AS normalized_rows
FROM read_parquet('data/processed/azure_focus_normalized.parquet');

-- Q02: normalized output schema
DESCRIBE
SELECT * FROM read_parquet('data/processed/azure_focus_normalized.parquet');

-- Q03: null counts for fields mapped from the source
SELECT
  COUNT(*) FILTER (WHERE BillingAccountId IS NULL) AS null_billing_account_id,
  COUNT(*) FILTER (WHERE SubAccountId IS NULL) AS null_sub_account_id,
  COUNT(*) FILTER (WHERE ProviderName IS NULL) AS null_provider_name,
  COUNT(*) FILTER (WHERE ServiceName IS NULL) AS null_service_name,
  COUNT(*) FILTER (WHERE ResourceId IS NULL) AS null_resource_id,
  COUNT(*) FILTER (WHERE RegionName IS NULL) AS null_region_name,
  COUNT(*) FILTER (WHERE ConsumedQuantity IS NULL) AS null_consumed_quantity,
  COUNT(*) FILTER (WHERE ConsumedUnit IS NULL) AS null_consumed_unit,
  COUNT(*) FILTER (WHERE BillingCurrency IS NULL) AS null_billing_currency,
  COUNT(*) FILTER (WHERE BilledCost IS NULL) AS null_billed_cost,
  COUNT(*) FILTER (WHERE ChargePeriodStart IS NULL) AS null_charge_period_start,
  COUNT(*) FILTER (WHERE ChargePeriodEnd IS NULL) AS null_charge_period_end
FROM read_parquet('data/processed/azure_focus_normalized.parquet');

-- Q04: exact full-row duplicate counts in normalized Parquet.
-- DISTINCT compares every normalized output column.
WITH total AS (
  SELECT COUNT(*) AS total_rows
  FROM read_parquet('data/processed/azure_focus_normalized.parquet')
),
unique_rows AS (
  SELECT COUNT(*) AS distinct_rows
  FROM (
    SELECT DISTINCT *
    FROM read_parquet('data/processed/azure_focus_normalized.parquet')
  ) AS distinct_data
)
SELECT total.total_rows,
       unique_rows.distinct_rows,
       total.total_rows - unique_rows.distinct_rows AS duplicate_extra_rows
FROM total CROSS JOIN unique_rows;

-- Q04B: exact full-row duplicate counts in the original source CSV.
-- Compare this result with Q04 to determine whether duplicates existed
-- before normalization or were introduced by the normalization pipeline.
WITH total AS (
  SELECT COUNT(*) AS total_source_rows
  FROM read_csv_auto(
    'data/raw/azure_billing_1m.csv', header=true, sample_size=-1
  )
),
unique_rows AS (
  SELECT COUNT(*) AS distinct_source_rows
  FROM (
    SELECT DISTINCT *
    FROM read_csv_auto(
      'data/raw/azure_billing_1m.csv', header=true, sample_size=-1
    )
  ) AS distinct_source_data
)
SELECT total.total_source_rows,
       unique_rows.distinct_source_rows,
       total.total_source_rows - unique_rows.distinct_source_rows
         AS source_duplicate_extra_rows
FROM total CROSS JOIN unique_rows;

-- Q04C: inspect up to five distinct normalized rows.
-- If only one row is returned, inspect the source and normalization mapping.
SELECT DISTINCT *
FROM read_parquet('data/processed/azure_focus_normalized.parquet')
LIMIT 5;

-- Q05: preserved BilledCost aggregate
SELECT
  COUNT(*) AS rows,
  SUM(BilledCost) AS total_billed_cost,
  MIN(BilledCost) AS minimum_billed_cost,
  MAX(BilledCost) AS maximum_billed_cost
FROM read_parquet('data/processed/azure_focus_normalized.parquet');

-- Q06: currency values and row counts (do not assume USD)
SELECT BillingCurrency, COUNT(*) AS rows, SUM(BilledCost) AS total_billed_cost
FROM read_parquet('data/processed/azure_focus_normalized.parquet')
GROUP BY BillingCurrency
ORDER BY BillingCurrency;

-- Q07: charge-period ordering; NULL values are reported separately in Q03
SELECT COUNT(*) AS invalid_charge_period_rows
FROM read_parquet('data/processed/azure_focus_normalized.parquet')
WHERE ChargePeriodStart IS NOT NULL
  AND ChargePeriodEnd IS NOT NULL
  AND ChargePeriodStart >= ChargePeriodEnd;

-- Q08: source vs normalized row count and BilledCost total
WITH source AS (
  SELECT COUNT(*) AS rows,
         SUM(TRY_CAST(BilledCost AS DECIMAL(38,10))) AS total_cost
  FROM read_csv_auto('data/raw/azure_billing_1m.csv', header=true, sample_size=-1)
),
normalized AS (
  SELECT COUNT(*) AS rows, SUM(BilledCost) AS total_cost
  FROM read_parquet('data/processed/azure_focus_normalized.parquet')
)
SELECT
  source.rows AS source_rows,
  normalized.rows AS normalized_rows,
  source.total_cost AS source_billed_cost,
  normalized.total_cost AS normalized_billed_cost,
  source.total_cost - normalized.total_cost AS cost_difference,
  source.rows = normalized.rows AS row_count_match,
  source.total_cost = normalized.total_cost AS cost_total_match
FROM source CROSS JOIN normalized;

-- Q09: confirm no fabricated EffectiveCost or BillingPeriod fields in output.
-- Expected: these columns are absent from this conservative output schema.
SELECT column_name
FROM (DESCRIBE SELECT * FROM read_parquet('data/processed/azure_focus_normalized.parquet'))
WHERE column_name IN ('EffectiveCost', 'BillingPeriodStart', 'BillingPeriodEnd');
