# FinOpsFlow – Day 3 Cost Analysis Report

## Project Details

- **Project:** FinOpsFlow – Cloud Cost Dashboard
- **Day:** 3
- **Contributor:** Vishnu
- **Analysis:** Cloud Billing Cost Analysis
- **Dataset:** data/raw/focus_sample_100000_data.csv
- **Total Records:** 100,000
- **Total Columns:** 44
- **Database:** DuckDB

## 1. Objective

The objective of this analysis is to examine cloud billing expenditure across different providers, services, and regions using SQL queries.

The analysis helps identify major cost contributors and understand cloud spending distribution.

## 2. SQL Queries Performed

A total of 10 SQL queries were developed and executed successfully.

1. Provider-wise Cost Analysis
2. Service-wise Cost Analysis
3. Top 10 Highest-Cost Services
4. Region-wise Cost Analysis
5. Highest-Spending Provider
6. Provider-wise Service Cost Analysis
7. Region-wise Provider Cost Analysis
8. Total Billing Expenditure
9. Number of Services
10. Number of Regions

## 3. Provider-wise Cost Analysis

| Provider | Total Cost |
|---|---:|
| AWS | 833.612324 |
| Microsoft | 567.210359 |
| Oracle | 26.083203 |
| Google Cloud | 0.016473 |

AWS has the highest total billing expenditure among the four providers.

## 4. Top 10 Highest-Cost Services

| Service | Total Cost |
|---|---:|
| Amazon Elastic Compute Cloud | 593.438674 |
| Virtual Machines | 168.243092 |
| Azure SQL Database | 149.038181 |
| SQL Database | 108.727350 |
| Amazon Relational Database Service | 65.514690 |
| Datadog | 40.982400 |
| Azure App Service | 35.978481 |
| AmazonCloudWatch | 33.489926 |
| Azure Synapse Analytics | 30.245704 |
| Amazon Virtual Private Cloud | 23.146970 |

Amazon Elastic Compute Cloud is the highest-cost service in the dataset.

## 5. Region-wise Cost Analysis

The five highest-cost regions are:

| Region | Total Cost |
|---|---:|
| US East (N. Virginia) | 372.456498 |
| West US 2 | 298.745057 |
| US West (Oregon) | 201.045038 |
| East US | 94.592778 |
| EU (Frankfurt) | 65.248555 |

The analysis also identified 44.406206 in billing costs associated with missing region values.

## 6. Highest-Spending Provider

The highest-spending provider is AWS, with a total cost of 833.612324.

## 7. Provider-wise Service Analysis

The provider-wise service query identified the cost contribution of individual services under each cloud provider.

The highest-cost service-provider combinations include:

- AWS – Amazon Elastic Compute Cloud: 593.438674
- Microsoft – Virtual Machines: 168.243092
- Microsoft – Azure SQL Database: 149.038181
- Microsoft – SQL Database: 108.727350
- AWS – Amazon Relational Database Service: 65.514690

## 8. Region-wise Provider Analysis

The region-wise provider query identified expenditure across regions and cloud providers.

Examples of major combinations include:

- AWS – US East (N. Virginia): 372.456498
- Microsoft – West US 2: 298.745057
- AWS – US West (Oregon): 201.045038
- Microsoft – East US: 94.592778
- AWS – EU (Frankfurt): 65.248555

## 9. Overall Billing Expenditure

**Total Billing Expenditure: 1,426.922359**

## 10. Service and Region Counts

- Total distinct services: 97
- Total distinct non-null regions: 64

The region count excludes NULL values because the SQL query uses `COUNT(DISTINCT RegionName)`.

## 11. Key Findings

1. AWS contributes the highest billing expenditure.
2. Amazon Elastic Compute Cloud is the highest-cost service.
3. US East (N. Virginia) is the highest-cost region.
4. The dataset contains 97 distinct services.
5. The dataset contains 64 distinct non-null regions.
6. Billing costs associated with missing region values require further investigation.
7. Some services and regions show negative net costs. These values should be investigated to understand possible credits, adjustments, or billing corrections.

## 12. Execution Details

The SQL queries were stored in:

`sql/cost_analysis.sql`

The Python execution script was:

`src/run_cost_analysis.py`

The script connected successfully to the DuckDB database and executed all 10 SQL queries.

**Execution Status: Successful**

## 13. Conclusion

The Day 3 cost analysis successfully examined billing expenditure across cloud providers, services, and regions.

The results identify AWS as the highest-spending provider and Amazon Elastic Compute Cloud as the highest-cost service.

These findings provide a foundation for further cloud cost analysis and dashboard development.

**Prepared from Vishnu's Day 3 SQL analysis and verified execution results.**