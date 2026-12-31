# Azure Billing Dataset – SQL Validation Report

## 1. Project Overview

This report documents the ingestion and validation of a synthetic Azure billing dataset containing 1 million records using DuckDB.

The objective was to verify dataset quality, schema consistency, billing accuracy, and CSV-to-Parquet data consistency.

**Dataset details:**

| Property | Value |
|---|---|
| Cloud Provider | Microsoft Azure |
| Total Records | 1,000,000 |
| Total Columns | 12 |
| Billing Currency | USD |
| Billing Period | January 2025 – December 2025 |
| Database | DuckDB |
| File Formats | CSV and Parquet |

## 2. Dataset Schema

The dataset contains the following 12 columns:

1. BillingAccountId
2. SubAccountId
3. ProviderName
4. ServiceName
5. ResourceId
6. Region
7. UsageQuantity
8. UsageUnit
9. BillingCurrency
10. BilledCost
11. ChargePeriodStart
12. ChargePeriodEnd

## 3. Data Quality Validation

All 16 SQL validation statements executed successfully.

### 3.1 Record and Schema Validation

| Validation | Result | Status |
|---|---:|---|
| Total records | 1,000,000 | PASS |
| Total columns | 12 | PASS |
| DuckDB loaded records | 1,000,000 | PASS |

### 3.2 NULL Value Validation

All 12 columns were checked for NULL values.

**Result:** Zero NULL values were found across all columns.

| Column | NULL Count |
|---|---:|
| BillingAccountId | 0 |
| SubAccountId | 0 |
| ProviderName | 0 |
| ServiceName | 0 |
| ResourceId | 0 |
| Region | 0 |
| UsageQuantity | 0 |
| UsageUnit | 0 |
| BillingCurrency | 0 |
| BilledCost | 0 |
| ChargePeriodStart | 0 |
| ChargePeriodEnd | 0 |

**Status: PASS**

### 3.3 Duplicate Validation

| Metric | Result |
|---|---:|
| Duplicate groups | 0 |
| Extra duplicate rows | 0 |

No duplicate records were identified by the validation query.

**Status: PASS**

### 3.4 Billing Cost Validation

| Metric | Value (USD) |
|---|---:|
| Total billed cost | 4,463,133.08 |
| Average cost per record | 4.4631 |
| Minimum cost | 0.0472 |
| Maximum cost | 66.8416 |

| Provider | Records | Total Cost (USD) |
|---|---:|---:|
| Microsoft | 1,000,000 | 4,463,133.08 |

**Status: PASS**

## 4. Service-Wise Cost Analysis

The following table presents the billing cost distribution across Azure services.

| Azure Service | Records | Total Cost (USD) | Cost Share |
|---|---:|---:|---:|
| Bandwidth | 79,896 | 1,088,904.59 | 24.40% |
| Azure Kubernetes Service | 99,829 | 915,970.73 | 20.52% |
| Blob Storage | 160,536 | 606,606.03 | 13.59% |
| Azure Functions | 79,820 | 501,803.34 | 11.24% |
| Azure Cosmos DB | 70,030 | 424,750.39 | 9.52% |
| Virtual Machines | 250,001 | 417,090.02 | 9.35% |
| Azure SQL Database | 139,815 | 408,286.81 | 9.15% |
| App Service | 120,073 | 99,721.15 | 2.23% |

**Key observations:**

- Bandwidth has the highest billing cost, contributing 24.40% of total expenditure.
- Azure Kubernetes Service contributes 20.52%.
- Blob Storage contributes 13.59%.
- App Service has the lowest billing cost share at 2.23%.

## 5. Region-Wise Cost Analysis

The dataset contains billing records across 10 Azure regions.

| Region | Records | Total Cost (USD) | Cost Share |
|---|---:|---:|---:|
| Australia East | 100,110 | 449,752.28 | 10.08% |
| East US 2 | 100,302 | 448,570.22 | 10.05% |
| Central India | 100,093 | 447,929.75 | 10.04% |
| East US | 99,601 | 447,412.06 | 10.02% |
| Southeast Asia | 100,171 | 446,744.52 | 10.01% |
| West US 2 | 99,961 | 446,343.26 | 10.00% |
| Central US | 100,286 | 445,481.09 | 9.98% |
| UK South | 100,041 | 445,244.80 | 9.98% |
| West Europe | 99,921 | 443,862.61 | 9.95% |
| North Europe | 99,514 | 441,792.48 | 9.90% |

**Observation:** Billing costs are distributed relatively evenly across the 10 regions. Australia East has the highest regional cost.

## 6. Currency Validation

| Metric | Result |
|---|---:|
| Billing currency | USD |
| Total records | 1,000,000 |
| Total billed cost | 4,463,133.08 |
| Average billed cost | 4.4631 |

All records use USD as the billing currency.

**Status: PASS**

## 7. Billing Period Validation

| Metric | Date |
|---|---|
| Earliest charge period start | 2025-01-01 |
| Latest charge period start | 2025-12-31 |
| Earliest charge period end | 2025-01-02 |
| Latest charge period end | 2026-01-01 |

| Validation | Result |
|---|---:|
| Invalid billing periods | 0 |

No invalid billing periods were detected.

**Status: PASS**

## 8. Negative Cost and Usage Validation

| Validation | Result |
|---|---:|
| Negative cost records | 0 |
| Zero cost records | 0 |
| Non-positive usage records | 0 |

No negative or zero billing costs and no non-positive usage quantities were detected.

**Status: PASS**

## 9. Account and Subaccount Validation

| Metric | Result |
|---|---:|
| Unique billing accounts | 5 |
| Unique subaccounts | 40 |
| Total records | 1,000,000 |

The dataset contains 5 unique billing accounts and 40 unique subaccounts.

**Status: PASS**

## 10. CSV vs Parquet Cost Validation

The total BilledCost values were independently calculated from the CSV and Parquet datasets using DuckDB.

Both totals were calculated using:

`SUM(CAST(BilledCost AS DECIMAL(38, 10)))`

| Metric | CSV | Parquet |
|---|---:|---:|
| Total BilledCost | 4,463,133.0793 | 4,463,133.0793 |

| Comparison | Result |
|---|---:|
| Difference | 0.0000 |
| Validation status | PASS |

**Conclusion:** Both file formats produce exactly the same aggregate billing cost at the tested precision. This confirms aggregate BilledCost consistency between CSV and Parquet.

Note: This comparison validates aggregate cost parity; it does not independently establish query performance or storage efficiency.

## 11. Overall Validation Summary

| No. | Validation | Result |
|---:|---|---|
| 1 | Record count validation | PASS |
| 2 | Column count validation | PASS |
| 3 | NULL value validation | PASS |
| 4 | Duplicate validation | PASS |
| 5 | Provider and cost validation | PASS |
| 6 | Service-wise cost analysis | PASS |
| 7 | Region-wise cost analysis | PASS |
| 8 | Currency validation | PASS |
| 9 | Billing period validation | PASS |
| 10 | Invalid billing period validation | PASS |
| 11 | Negative cost and usage validation | PASS |
| 12 | DuckDB record count validation | PASS |
| 13 | Billing account validation | PASS |
| 14 | Subaccount validation | PASS |
| 15 | Total billing cost validation | PASS |
| 16 | CSV vs Parquet cost comparison | PASS |

## 12. Conclusion

The Azure billing dataset containing 1 million records was successfully loaded and validated using DuckDB.

All 16 SQL validation statements completed successfully.

The validation confirmed:

- 1 million records and 12 columns.
- No NULL values or duplicate groups detected.
- No invalid billing periods.
- No negative costs, zero costs, or non-positive usage quantities.
- Five unique billing accounts and 40 unique subaccounts.
- Total billed cost of USD 4,463,133.08.
- Matching CSV and Parquet aggregate billing costs, with zero difference.

The validation demonstrates that the generated Azure billing dataset passes the implemented data-quality checks and that the CSV and Parquet versions have consistent aggregate billing costs.

**Overall Result: ALL 16 SQL VALIDATION STATEMENTS PASSED.**

### Benchmark

<!-- BEGIN:BENCHMARK -->
| Metric | Value |
|---|---|
| Dataset name | azure_billing_1m |
| Number of rows | 1,000,000 |
| CSV file size (MB) | 276.52 |
| Parquet file size (MB) | 33.67 |
| CSV read time (s) | 0.782 |
| Parquet write time (s) | 0.751 |
| Parquet read time (s) | 0.2 |
| DuckDB loaded row count | 1,000,000 |
| Compression type | snappy |
| CSV / Parquet size ratio | 8.21x |
| CSV read / Parquet read time ratio | 3.91x |
<!-- END:BENCHMARK -->

### Sql Results

<!-- BEGIN:SQL_RESULTS -->
#### Q01 - Total row count

| total_rows |
|---|
| 1000000 |

#### Q02 - Total column count

| total_columns |
|---|
| 12 |

#### Q03 - NULL value checks

| null_BillingAccountId | null_SubAccountId | null_ProviderName | null_ServiceName | null_ResourceId | null_Region | null_UsageQuantity | null_UsageUnit | null_BillingCurrency | null_BilledCost | null_ChargePeriodStart | null_ChargePeriodEnd |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

#### Q04 - Duplicate record check

| duplicate_groups | extra_duplicate_rows |
|---|---|
| 0 | 0 |

#### Q05 - Provider-wise cost analysis

| ProviderName | row_count | total_cost_usd | avg_cost_usd | min_cost_usd | max_cost_usd |
|---|---|---|---|---|---|
| Microsoft | 1000000 | 4463133.08 | 4.4631 | 0.0472 | 66.8416 |

#### Q06 - Service-wise cost analysis

| ServiceName | row_count | total_cost_usd | avg_cost_usd | pct_of_total_cost |
|---|---|---|---|---|
| Bandwidth | 79896 | 1088904.59 | 13.629 | 24.4 |
| Azure Kubernetes Service | 99829 | 915970.73 | 9.1754 | 20.52 |
| Blob Storage | 160536 | 606606.03 | 3.7786 | 13.59 |
| Azure Functions | 79820 | 501803.34 | 6.2867 | 11.24 |
| Azure Cosmos DB | 70030 | 424750.39 | 6.0653 | 9.52 |
| Virtual Machines | 250001 | 417090.02 | 1.6684 | 9.35 |
| Azure SQL Database | 139815 | 408286.81 | 2.9202 | 9.15 |
| App Service | 120073 | 99721.15 | 0.8305 | 2.23 |

#### Q07 - Region-wise cost analysis

| Region | row_count | total_cost_usd | avg_cost_usd | pct_of_total_cost |
|---|---|---|---|---|
| australiaeast | 100110 | 449752.28 | 4.4926 | 10.08 |
| eastus2 | 100302 | 448570.22 | 4.4722 | 10.05 |
| centralindia | 100093 | 447929.75 | 4.4751 | 10.04 |
| eastus | 99601 | 447412.06 | 4.492 | 10.02 |
| southeastasia | 100171 | 446744.52 | 4.4598 | 10.01 |
| westus2 | 99961 | 446343.26 | 4.4652 | 10.0 |
| centralus | 100286 | 445481.09 | 4.4421 | 9.98 |
| uksouth | 100041 | 445244.8 | 4.4506 | 9.98 |
| westeurope | 99921 | 443862.61 | 4.4421 | 9.95 |
| northeurope | 99514 | 441792.48 | 4.4395 | 9.9 |

#### Q08 - Currency-wise cost analysis

| BillingCurrency | row_count | total_cost | avg_cost |
|---|---|---|---|
| USD | 1000000 | 4463133.08 | 4.4631 |

#### Q09 - Minimum and maximum charge periods

| earliest_charge_period_start | latest_charge_period_start | earliest_charge_period_end | latest_charge_period_end |
|---|---|---|---|
| 2025-01-01 00:00:00 | 2025-12-31 00:00:00 | 2025-01-02 00:00:00 | 2026-01-01 00:00:00 |

#### Q10 - Invalid billing period check

| invalid_billing_periods |
|---|
| 0 |

#### Q11 - Negative billing cost and usage checks

| negative_cost_rows | zero_cost_rows | non_positive_usage_rows |
|---|---|---|
| 0 | 0 | 0 |

#### Q12 - Confirm DuckDB loaded row count

| duckdb_row_count |
|---|
| 1000000 |

#### Q13 - Distinct billing accounts

| unique_billing_accounts |
|---|
| 5 |

#### Q14 - Distinct subaccounts

| unique_subaccounts |
|---|
| 40 |

#### Q15 - Overall billing cost verification

| total_records | total_billed_cost | minimum_cost | maximum_cost |
|---|---|---|---|
| 1000000 | 4463133.08 | 0.0472 | 66.8416 |

#### Q16 - CSV vs Parquet total BilledCost comparison

| csv_total_billed_cost | parquet_total_billed_cost | difference | validation_status |
|---|---|---|---|
| 4463133.0793000000 | 4463133.0793000000 | 0E-10 | PASS |

<!-- END:SQL_RESULTS -->

### Run Info

<!-- BEGIN:RUN_INFO -->
- Executed on: 2026-12-21 18:30:49
- Python 3.14.3, pandas 3.1.2, PyArrow 27.0.0, DuckDB 2.0.1
- Platform: Windows-11-10.0.26300-SP0
<!-- END:RUN_INFO -->
