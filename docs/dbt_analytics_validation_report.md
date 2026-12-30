# dbt Analytics Validation Report

## 1. Scope
Validated the FinOpsFlow dbt staging, intermediate, and mart models.

## 2. Analytics Models
- mart_daily_cost: Aggregates billing records by date, provider, and currency.
- mart_account_cost: Aggregates billing records by account, provider, and currency.
- mart_service_category_cost: Aggregates billing records by provider, service category, and currency.

## 3. Data Quality Checks
- Existing not-null tests for required fields passed.
- Added assert_positive_record_counts.sql to verify that TotalRecords is positive in all three mart models.
- Nullable fields such as BillingCurrency, ServiceCategory, and EffectiveCost were not incorrectly required to be populated.

## 4. dbt Build Results
- Models: 8
- Data tests: 8
- Total successful operations: 16
- Passed: 16
- Warnings: 0
- Errors: 0

## 5. Source Mapping and Validation Notes
- Unsupported AWS cost mappings were removed.
- Azure EffectiveCost is left NULL where no supported source mapping exists.
- ServiceCategory is not inferred from unsupported service fields.
- Azure source overlap was checked using normalized row and billing-key comparisons. No matches were found in those comparisons.
- Source data files are local and ignored by Git; they must be provisioned separately for reproducibility.

## 6. Conclusion
The dbt analytics models and all eight data tests completed successfully against the isolated review database.
