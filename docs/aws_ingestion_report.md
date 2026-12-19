# AWS CUR Mock Dataset Ingestion and Validation Report

## 1. Overview

This report describes the separate AWS CUR mock dataset ingestion pipeline developed for FinOpsFlow.

The pipeline generates synthetic AWS CUR-style billing records, converts the CSV dataset into Parquet format, loads the data into DuckDB, and performs validation and cost analysis.

All billing records are synthetic mock data and do not contain actual customer billing information.

## 2. Dataset Details

- Dataset: AWS CUR Mock Dataset
- Records: 10,000
- Columns: 13
- Accounts: 5 synthetic AWS accounts
- Services: AmazonEC2, AmazonS3, AmazonRDS, AWSLambda and AmazonEBS
- Regions: us-east-1, us-west-2, ap-south-1 and eu-west-1

### Dataset Columns

1. bill/BillingPeriodStartDate
2. bill/BillingPeriodEndDate
3. lineItem/UsageAccountId
4. lineItem/LineItemType
5. lineItem/ProductCode
6. lineItem/UsageType
7. lineItem/Operation
8. lineItem/UsageAmount
9. lineItem/UnblendedRate
10. lineItem/UnblendedCost
11. product/region
12. product/servicecode
13. lineItem/ResourceId

## 3. Ingestion Pipeline

The separate AWS ingestion pipeline performs the following operations:

1. Reads the AWS CUR mock CSV file.
2. Loads the records into DuckDB.
3. Creates a separate table named `aws_billing`.
4. Converts the CSV dataset into Parquet format.
5. Performs validation and cost analysis.

## 4. Validation Results

| Validation | Result |
|---|---:|
| Total records | 10,000 |
| Total columns | 13 |
| NULL values | 0 |
| Duplicate records | 0 |
| Total AWS cost | 196,213.393988 |

All validation checks passed.

## 5. Service-wise Cost Analysis

| AWS Service | Records | Total Cost |
|---|---:|---:|
| AmazonRDS | 1,968 | 83,014.618106 |
| AmazonEC2 | 2,013 | 50,287.987577 |
| AmazonEBS | 2,024 | 37,943.416772 |
| AmazonS3 | 1,947 | 24,957.061458 |
| AWSLambda | 2,048 | 10.310075 |

## 6. Account-wise Cost Analysis

| Account ID | Records | Total Cost |
|---|---:|---:|
| 100000000002 | 2,008 | 40,418.774819 |
| 100000000003 | 2,032 | 39,216.627875 |
| 100000000001 | 1,999 | 39,144.458872 |
| 100000000004 | 1,966 | 38,758.657043 |
| 100000000005 | 1,995 | 38,674.875379 |

## 7. CSV and Parquet Consistency

The CSV and Parquet datasets were checked for record count and total cost.

- CSV records: 10,000
- Parquet records: 10,000
- CSV total cost: 196,213.393988
- Parquet total cost: 196,213.393988

Both formats contain matching record counts and cost totals.

## 8. Conclusion

The separate AWS CUR mock dataset ingestion pipeline was successfully implemented.

The dataset was loaded into DuckDB as `aws_billing`, converted into Parquet format, and validated successfully. Service-wise and account-wise cost analysis was also completed.

This implementation is separate from the existing general FOCUS ingestion and data-quality pipeline.