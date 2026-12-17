# FinOpsFlow – Day 3 Consolidated Data Quality and Cost Analysis Report

## Project
FinOpsFlow – Cloud Cost Dashboard

## Prepared By
Atharv – Team One Leader

## Objective
To consolidate the Day 3 data-quality validation and cloud billing cost analysis results, identify major spending patterns, and summarize the findings from the billing dataset.

## 1. Dataset Overview

- Dataset:'data/raw/focus_sample_100000_data.csv'
- Total records: 100,000
- Total columns: 44
- Database: DuckDB
- Table: `billing`

## 2. Data Quality Analysis

The data-quality validation script developed by Priyanka was executed successfully.

| Validation | Result |
|---|---:|
| Total records | 100,000 |
| Total columns | 44 |
| Duplicate rows | 0 |
| Missing-value occurrences | 908,640 |
| Invalid numeric occurrences | 0 |
| Invalid date occurrences | 0 |
| Invalid date-range records | 0 |

### Data Quality Findings

- The dataset contains no duplicate rows.
- Missing values were identified and reported for further review.
- No invalid numeric values were detected.
- No invalid dates or date-range records were detected.
Missing values are reported across multiple columns. They should be assessed according to business relevance before deciding whether to retain, replace, or exclude affected records.

## 3. Cloud Cost Analysis

Vishnu's 10 SQL cost-analysis queries were executed successfully against the DuckDB billing database.

### 3.1 Provider-wise Cost Analysis

| Cloud Provider | Total Cost |
|---|---:|
| AWS | 833.612324 |
| Microsoft | 567.210359 |
| Oracle | 26.083203 |
| Google Cloud | 0.016473 |
| **Total** | **1426.922359** |

AWS represents the highest expenditure among the providers.

### 3.2 Top 5 Highest-Cost Services

| Service | Total Cost |
|---|---:|
| Amazon Elastic Compute Cloud | 593.438674 |
| Virtual Machines | 168.243092 |
| Azure SQL Database | 149.038181 |
| SQL Database | 108.727350 |
| Amazon Relational Database Service | 65.514690 |

Amazon Elastic Compute Cloud is the highest-cost service in the dataset.

### 3.3 Region-wise Cost Analysis

| Region | Total Cost |
|---|---:|
| US East (N. Virginia) | 372.456498 |
| West US 2 | 298.745057 |
| US West (Oregon) | 201.045038 |
| East US | 94.592778 |
| EU (Frankfurt) | 65.248555 |

US East (N. Virginia) has the highest recorded regional expenditure.

The dataset also contains 44.406206 in expenditure associated with missing region values.

### 3.4 Overall Billing Statistics

| Metric | Result |
|---|---:|
| Total billing expenditure | 1426.922359 |
| Distinct services | 97 |
| Distinct non-null regions | 64 |
| Highest-spending provider | AWS |

## 4. Key Business Insights

1. AWS contributes the largest share of total cloud expenditure.
2. Amazon Elastic Compute Cloud is the highest-cost service.
3. US East (N. Virginia) is the highest-spending region.
4. Microsoft is the second-highest-spending cloud provider.
5. The billing dataset contains 97 distinct services.
6. Missing region information affects regional cost reporting.
7. Negative cost totals appear for some services and regions and should be investigated as possible billing adjustments or credits.

## 5. Recommendations

- Monitor AWS expenditure, especially EC2-related costs.
- Review high-cost services regularly to identify optimization opportunities.
- Investigate missing region information to improve reporting accuracy.
- Review negative billing values to understand adjustments and credits.
- Continue automated data-quality checks before dashboard generation.

## 6. Team Contributions

| Team Member | Contribution | Status |
|---|---|---|
| Priyanka | Day 3 data-quality validation | Execution verified |
| Vishnu | Day 3 SQL cost analysis – 10 queries | Execution verified |
| Vijayasri | Day 3 contribution | Awaiting confirmation |
| Atharv | Consolidated analysis and team integration | Committed and pushed |

## 7. Conclusion

Day 3 analysis successfully covered data-quality validation and cloud billing cost analysis using Python, Pandas, SQL, and DuckDB.

The analysis identified major cloud spending contributors, high-cost services, regional expenditure patterns, and data-quality issues requiring further attention.

These findings provide a foundation for the next stage of the FinOpsFlow Cloud Cost Dashboard project.
Day 3 integration has been pushed to the day3-cost-analysis-integration branch for review and is awaiting merge into main. Final team closure remains subject to confirmation of pending member contributions and review of their submissions.

