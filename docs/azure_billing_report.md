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
