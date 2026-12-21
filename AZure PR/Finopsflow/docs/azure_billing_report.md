# Azure Billing – 1 Million Row Dataset Validation Report

## 1. Overview

This report documents the validation and analysis of the synthetic Azure billing dataset created for the FinOpsFlow project.

The dataset was loaded from Parquet into DuckDB and validated using 15 SQL queries.

**Validation status:** Successfully completed.

## 2. Dataset Summary

| Metric | Result |
|---|---:|
| Cloud Provider | Microsoft Azure |
| Total Records | 1,000,000 |
| Total Columns | 12 |
| Unique Billing Accounts | 5 |
| Unique Subaccounts | 40 |
| Billing Currency | USD |
| Total Billed Cost | $4,463,133.08 |
| Minimum Cost | $0.0472 |
| Maximum Cost | $66.8416 |

## 3. Data Quality Validation

The following checks were performed:

| Validation Check | Result | Status |
|---|---:|---|
| Total row count | 1,000,000 | PASS |
| Total column count | 12 | PASS |
| NULL values across all columns | 0 | PASS |
| Duplicate groups | 0 | PASS |
| Extra duplicate rows | 0 | PASS |
| Invalid billing periods | 0 | PASS |
| Negative cost rows | 0 | PASS |
| Zero cost rows | 0 | PASS |
| Non-positive usage rows | 0 | PASS |

All 12 columns were checked for NULL values. No NULL values were found.

No duplicate records or invalid billing periods were detected.

## 4. Provider-Wise Cost Analysis

| Provider | Records | Total Cost (USD) |
|---|---:|---:|
| Microsoft | 1,000,000 | $4,463,133.08 |

The dataset contains billing records from Microsoft Azure only.

## 5. Service-Wise Cost Analysis

| Service | Records | Total Cost (USD) | Cost Share |
|---|---:|---:|---:|
| Bandwidth | 79,896 | $1,088,904.59 | 24.40% |
| Azure Kubernetes Service | 99,829 | $915,970.73 | 20.52% |
| Blob Storage | 160,536 | $606,606.03 | 13.59% |
| Azure Functions | 79,820 | $501,803.34 | 11.24% |
| Azure Cosmos DB | 70,030 | $424,750.39 | 9.52% |
| Virtual Machines | 250,001 | $417,090.02 | 9.35% |
| Azure SQL Database | 139,815 | $408,286.81 | 9.15% |
| App Service | 120,073 | $99,721.15 | 2.23% |

**Key finding:** Bandwidth has the highest expenditure, accounting for 24.40% of the total billing cost. Azure Kubernetes Service is the second-highest cost contributor.

## 6. Region-Wise Cost Analysis

| Region | Records | Total Cost (USD) | Cost Share |
|---|---:|---:|---:|
| australiaeast | 100,110 | $449,752.28 | 10.08% |
| eastus2 | 100,302 | $448,570.22 | 10.05% |
| centralindia | 100,093 | $447,929.75 | 10.04% |
| eastus | 99,601 | $447,412.06 | 10.02% |
| southeastasia | 100,171 | $446,744.52 | 10.01% |
| westus2 | 99,961 | $446,343.26 | 10.00% |
| centralus | 100,286 | $445,481.09 | 9.98% |
| uksouth | 100,041 | $445,244.80 | 9.98% |
| westeurope | 99,921 | $443,862.61 | 9.95% |
| northeurope | 99,514 | $441,792.48 | 9.90% |

The highest regional expenditure is in australiaeast, with $449,752.28.

## 7. Currency Validation

| Currency | Records | Total Cost (USD) |
|---|---:|---:|
| USD | 1,000,000 | $4,463,133.08 |

All billing records use USD. No other currency values were found.

## 8. Billing Period Validation

| Metric | Date |
|---|---|
| Earliest Charge Period Start | 2025-01-01 |
| Latest Charge Period Start | 2025-12-31 |
| Earliest Charge Period End | 2025-01-02 |
| Latest Charge Period End | 2026-01-01 |
| Invalid Billing Periods | 0 |

All billing periods passed the validation check.

## 9. Cost and Usage Quality Checks

| Check | Result |
|---|---:|
| Negative cost records | 0 |
| Zero cost records | 0 |
| Non-positive usage records | 0 |

No negative or zero billed-cost records were identified. All usage quantities were positive.

## 10. Overall Validation Summary

The final SQL validation produced the following results:

| Metric | Final Result |
|---|---:|
| Total Records | 1,000,000 |
| Unique Billing Accounts | 5 |
| Unique Subaccounts | 40 |
| Total Billed Cost | $4,463,133.08 |
| Minimum Billed Cost | $0.0472 |
| Maximum Billed Cost | $66.8416 |
| SQL Statements Executed | 15 |
| SQL Statements Successful | 15 |

## 11. Conclusion

The synthetic Azure billing dataset containing 1 million records was successfully loaded into DuckDB and validated using 15 SQL statements.

The validation confirmed:

- Correct record and column counts.
- No NULL values across the 12 columns.
- No duplicate records.
- No invalid billing periods.
- No negative or zero billing costs.
- No non-positive usage quantities.
- Successful provider-wise, service-wise, region-wise, and currency-wise cost aggregations.

The dataset is ready for the next stages of the FinOpsFlow project, subject to any additional requirements for schema standardization and performance benchmarking.

**Note:** This is a synthetic Azure billing dataset generated for project development and testing. It does not represent actual Microsoft Azure customer billing records.
