# FinOpsFlow – Azure Billing SQL Validation Report

## 1. Project Overview

**Project Name:** FinOpsFlow – Cloud Cost Optimization and FinOps Analytics  
**Module:** Azure Billing Data Validation and Cost Analysis  
**Cloud Provider:** Microsoft Azure  
**Database:** DuckDB  
**Dataset Size:** 1,000,000 records  
**Total Columns:** 12  
**Currency:** USD  
**Validation Queries:** 11  

### Objective

The objective of this validation is to verify the accuracy, consistency, completeness, and reliability of the generated Azure billing dataset using SQL queries in DuckDB.

The validation covers record counts, schema structure, NULL values, duplicate records, provider-wise costs, service-wise costs, region-wise costs, currency distribution, billing periods, and invalid billing records.

## 2. Dataset Structure

The Azure billing dataset contains the following 12 columns:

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

## 3. SQL Validation Results

### Q01. Total Row Count

**Purpose:** Verify the total number of records in the billing dataset.

- Expected: 1,000,000
- Actual: 1,000,000
- Result: PASS

### Q02. Total Column Count

**Purpose:** Verify that the dataset contains the expected number of columns.

- Expected: 12
- Actual: 12
- Result: PASS

### Q03. NULL Value Checks

**Purpose:** Identify missing values across all 12 columns.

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

**Result:** PASS – No NULL values detected.

### Q04. Duplicate Record Check

**Purpose:** Identify duplicate records across all 12 columns.

| Metric | Result |
|---|---:|
| Duplicate Groups | 0 |
| Extra Duplicate Rows | 0 |

**Result:** PASS – No duplicate records detected.

### Q05. Provider-wise Cost Analysis

**Purpose:** Calculate the total, average, minimum, and maximum billing costs for each provider.

| Provider | Records | Total Cost (USD) | Average Cost (USD) | Minimum | Maximum |
|---|---:|---:|---:|---:|---:|
| Microsoft | 1,000,000 | 4,463,133.08 | 4.4631 | 0.0472 | 66.8416 |

**Observation:** All billing records belong to Microsoft, which is consistent with the Azure-specific dataset.

**Result:** PASS

### Q06. Service-wise Cost Analysis

**Purpose:** Analyze billing costs across Azure services and identify major cost contributors.

| Azure Service | Records | Total Cost (USD) | Average Cost (USD) | Cost Share |
|---|---:|---:|---:|---:|
| Bandwidth | 79,896 | 1,088,904.59 | 13.6290 | 24.40% |
| Azure Kubernetes Service | 99,829 | 915,970.73 | 9.1754 | 20.52% |
| Blob Storage | 160,536 | 606,606.03 | 3.7786 | 13.59% |
| Azure Functions | 79,820 | 501,803.34 | 6.2867 | 11.24% |
| Azure Cosmos DB | 70,030 | 424,750.39 | 6.0653 | 9.52% |
| Virtual Machines | 250,001 | 417,090.02 | 1.6684 | 9.35% |
| Azure SQL Database | 139,815 | 408,286.81 | 2.9202 | 9.15% |
| App Service | 120,073 | 99,721.15 | 0.8305 | 2.23% |

**Key Observations:**

- Bandwidth contributes the highest billing cost at 24.40%.
- Azure Kubernetes Service is the second-largest cost contributor at 20.52%.
- App Service has the lowest total billing cost at 2.23%.
- Virtual Machines account for the highest number of records (250,001).

**Result:** PASS

### Q07. Region-wise Cost Analysis

**Purpose:** Compare billing costs across Azure geographical regions.

| Region | Records | Total Cost (USD) | Cost Share |
|---|---:|---:|---:|
| australiaeast | 100,110 | 449,752.28 | 10.08% |
| eastus2 | 100,302 | 448,570.22 | 10.05% |
| centralindia | 100,093 | 447,929.75 | 10.04% |
| eastus | 99,601 | 447,412.06 | 10.02% |
| southeastasia | 100,171 | 446,744.52 | 10.01% |
| westus2 | 99,961 | 446,343.26 | 10.00% |
| centralus | 100,286 | 445,481.09 | 9.98% |
| uksouth | 100,041 | 445,244.80 | 9.98% |
| westeurope | 99,921 | 443,862.61 | 9.95% |
| northeurope | 99,514 | 441,792.48 | 9.90% |

**Key Observations:**

- Australia East has the highest regional billing cost at USD 449,752.28.
- North Europe has the lowest regional billing cost at USD 441,792.48.
- Costs are distributed relatively evenly across the ten regions.

**Result:** PASS

### Q08. Currency-wise Cost Analysis

**Purpose:** Verify billing currency distribution and associated costs.

| Currency | Records | Total Cost (USD) | Average Cost (USD) |
|---|---:|---:|---:|
| USD | 1,000,000 | 4,463,133.08 | 4.4631 |

**Observation:** All records use USD as the billing currency.

**Result:** PASS

### Q09. Minimum and Maximum Charge Periods

**Purpose:** Verify the date range covered by the billing records.

| Metric | Date |
|---|---|
| Earliest Charge Period Start | 2025-01-01 |
| Latest Charge Period Start | 2025-12-31 |
| Earliest Charge Period End | 2025-01-02 |
| Latest Charge Period End | 2026-01-01 |

**Observation:** The dataset covers billing periods throughout calendar year 2025.

**Result:** PASS

### Q10. Invalid Billing Period Check

**Purpose:** Verify that every billing period has an end date later than its start date.

| Metric | Result |
|---|---:|
| Invalid Billing Periods | 0 |

**Expected:** 0

**Result:** PASS – All billing periods are valid.

### Q11. Negative Billing Cost and Usage Check

**Purpose:** Identify negative costs, zero costs, and non-positive usage quantities.

| Validation Metric | Result |
|---|---:|
| Negative Cost Rows | 0 |
| Zero Cost Rows | 0 |
| Non-positive Usage Rows | 0 |

**Expected:** 0 for all checks.

**Result:** PASS – No invalid cost or usage records detected.

## 4. Overall Validation Summary

| Query | Validation | Status |
|---|---|---|
| Q01 | Total Row Count | PASS |
| Q02 | Total Column Count | PASS |
| Q03 | NULL Value Checks | PASS |
| Q04 | Duplicate Record Check | PASS |
| Q05 | Provider-wise Cost Analysis | PASS |
| Q06 | Service-wise Cost Analysis | PASS |
| Q07 | Region-wise Cost Analysis | PASS |
| Q08 | Currency-wise Cost Analysis | PASS |
| Q09 | Charge Period Validation | PASS |
| Q10 | Invalid Billing Period Check | PASS |
| Q11 | Negative Cost and Usage Check | PASS |

**Total Queries Executed:** 11  
**Successful Validations:** 11  
**Failed Validations:** 0  

## 5. Key Findings

1. The dataset contains 1 million billing records and 12 columns.
2. No NULL values or duplicate records were detected.
3. Total Azure billing cost is USD 4,463,133.08.
4. Bandwidth is the largest service-level cost contributor.
5. Australia East has the highest regional billing cost.
6. All billing records use USD.
7. Billing periods are valid and cover the year 2025.
8. No negative costs, zero costs, or non-positive usage quantities were identified.

## 6. Conclusion

The Azure billing dataset successfully passed all 11 SQL validation checks performed using DuckDB.

The validation confirms that the dataset meets the tested structural, completeness, uniqueness, and billing-period requirements. The cost analysis also provides useful insights into service-wise and region-wise expenditure distribution.

These results establish a reliable foundation for further Azure billing analytics, CSV-to-Parquet conversion, large-scale data processing, and performance benchmarking within the FinOpsFlow project.

**Final Status: All 11 SQL Validation Queries Passed.**

---

**Project:** FinOpsFlow – Cloud Cost Optimization and FinOps Analytics  
**Module:** Azure Billing SQL Validation  
**Technology:** Python, SQL, DuckDB
