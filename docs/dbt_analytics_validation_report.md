# dbt Analytics Validation Report

## 1. Scope
Validated the FinOpsFlow dbt staging, intermediate, and mart models using dbt Core and the DuckDB adapter.

## 2. Analytics Models
- Staging: FOCUS, AWS, Azure, and generated Azure billing models.
- Intermediate: int_billing_union combines all four staging models using an explicit 17-column projection and UNION ALL.
- Marts:
  - mart_daily_cost: Aggregates billing records by date, provider, and currency.
  - mart_account_cost: Aggregates billing records by account, provider, and currency.
  - mart_service_category_cost: Aggregates billing records by provider, service category, and currency.

## 3. Source Mapping and Validation
- Verified that all four required Parquet source files exist at their configured local paths.
- AWS UsageAmount is mapped to UsageQuantity.
- AWS UsageType is not treated as a standardized UsageUnit.
- AWS BillingPeriodStartDate and BillingPeriodEndDate are not mapped to ChargePeriodStart and ChargePeriodEnd.
- AWS UnblendedCost is retained as the available AWS cost measure; it is not assumed to be semantically identical to FOCUS BilledCost.
- Unsupported AWS fields, including EffectiveCost, BillingCurrency, and charge-period dates, remain NULL.
- Azure EffectiveCost remains NULL where no supported source mapping exists.
- ServiceCategory is not inferred from unsupported source fields.
- NULL cost values are not converted to zero. SUM ignores individual NULL values and remains NULL when all values in a group are NULL.

## 4. Data Quality Checks
- Source duplicate checks passed for FOCUS, AWS, Azure, and generated Azure.
- Exact normalized full-record overlap check between the two Azure datasets returned no matches.
- AWS staging validation confirmed source and staging row counts match and BilledCost totals match the source UnblendedCost total within the configured tolerance.
- Union row-count validation passed.
- Required ProviderName and existing mart not-null checks passed.
- Positive record-count validation passed.
- Nullable fields such as BillingCurrency, ServiceCategory, EffectiveCost, UsageUnit, and unsupported charge-period dates are not incorrectly required to be populated.

## 5. dbt Build and Test Results
Environment:
- dbt Core: 1.12.8
- dbt-duckdb: 1.12.0
- Models: 8
- Sources: 4
- Data tests: 20

Latest complete dbt build:
- Successful operations: 28/28
- Passed: 28
- Warnings: 0
- Errors: 0
- Skipped: 0

Separate complete dbt test run:
- Passed: 20
- Warnings: 0
- Errors: 0
- Skipped: 0

## 6. Source File Reproducibility
The following Parquet files are required:
- data/billing.parquet
- data/aws/aws_cur_mock.parquet
- data/azure/generated_azure_billing_1m.parquet
- data/azure/azure_billing_1m.parquet

These files are local and ignored by Git. They must be provisioned separately at the configured relative paths before running the project in another environment. The data files were not force-added to the repository.

## 7. Conclusion
The latest complete dbt build and separate test run completed successfully. All 8 models were built and all 20 data tests passed against the local DuckDB development database.


## Final Week 2 Verification

- Execution date: 2027-01-01 13:32:07
- Command: `dbt build --project-dir dbt`
- Build result: SUCCESS
- Execution summary: PASS=28 WARN=0 ERROR=0 SKIP=0
- Intermediate union projection: 17 columns.
- AWS BilledCost: NULL.
- AWS UnblendedCost: matches source total.
- AWS EffectiveCost: NULL.
- AWS row count validation: included.
- Fresh execution evidence: `docs\evidence\dbt_week2_final_20270101_133145.log`

