# AWS CUR Mock Dataset Ingestion and Validation Report

## 1. Overview

This report describes the large-scale AWS CUR mock dataset ingestion pipeline developed for FinOpsFlow.

The pipeline generates 1 million synthetic AWS CUR-style billing records, converts the CSV dataset into Parquet format, loads the data into DuckDB, and performs validation and cost analysis.

All billing records are synthetic mock data and do not contain actual customer billing information. The generated rates and costs are illustrative and are not actual AWS pricing.

## 2. Dataset Details

- Dataset: AWS CUR Mock Dataset
- Records: 1,000,000
- Columns: 13
- Accounts: 5 synthetic AWS accounts
- Services: AmazonEC2, AmazonS3, AmazonRDS, AWSLambda and AmazonEBS
- Regions: us-east-1, us-west-2, ap-south-1 and eu-west-1
- Account/service combinations: 25
- Billing period: November 2026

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

1. Generates 1 million synthetic AWS CUR-style billing records.
2. Reads the AWS CUR mock CSV file.
3. Loads the records into DuckDB.
4. Creates a separate table named `aws_billing`.
5. Converts the ingested data into Parquet format.
6. Performs record count, schema, NULL and duplicate validation.
7. Calculates service-wise and account-wise costs.
8. Verifies CSV-to-Parquet record count and cost consistency.

## 4. Validation Results

| Validation | Result |
|---|---:|
| Total records | 1,000,000 |
| Total columns | 13 |
| Rows containing NULL values | 0 |
| Duplicate records | 0 |
| Distinct accounts | 5 |
| Distinct services | 5 |
| Account/service combinations | 25 |
| Total AWS cost | 19,495,631.614647 |

All validation checks passed.

## 5. Service-wise Cost Analysis

| AWS Service | Records | Total Cost |
|---|---:|---:|
| AmazonRDS | 200,000 | 8,246,234.356554 |
| AmazonEC2 | 200,000 | 5,002,917.702513 |
| AmazonEBS | 200,000 | 3,749,175.717322 |
| AmazonS3 | 200,000 | 2,496,300.269527 |
| AWSLambda | 200,000 | 1,003.568731 |

## 6. Account-wise Cost Analysis

| Account ID | Records | Total Cost |
|---|---:|---:|
| 100000000004 | 200,000 | 3,904,695.287391 |
| 100000000003 | 200,000 | 3,904,039.582598 |
| 100000000005 | 200,000 | 3,899,116.708965 |
| 100000000002 | 200,000 | 3,896,061.949604 |
| 100000000001 | 200,000 | 3,891,718.086089 |

## 7. CSV and Parquet Consistency

The CSV and Parquet datasets were checked for record count and total cost.

| Metric | CSV | Parquet |
|---|---:|---:|
| Records | 1,000,000 | 1,000,000 |
| Total cost | 19,495,631.614647 | 19,495,631.614647 |
| File size | 169.27 MB | 25.82 MB |

Both formats contain matching record counts and total cost.

### Storage Efficiency

The Parquet file uses approximately 84.75% less storage than the CSV file.

## 8. Output Files

- CSV: `data/aws/aws_cur_mock.csv`
- Parquet: `data/aws/aws_cur_mock.parquet`
- DuckDB table: `aws_billing`
- Generator: `src/generate_aws_cur.py`
- Ingestion pipeline: `src/aws_ingestion.py`
- Validation script: `src/validate_aws_cur.py`
- Parquet verification script: `src/verify_aws_parquet.py`

## 9. Conclusion

The AWS CUR mock dataset was successfully upgraded from 10,000 to 1 million synthetic records while maintaining the existing 13-column schema.

The dataset was loaded into DuckDB as a separate `aws_billing` table and converted into Parquet format. Record count, NULL values, duplicate records, account/service combinations and total cost were validated successfully.

CSV and Parquet consistency checks confirmed matching record counts and total billing costs. Parquet conversion reduced storage requirements by approximately 84.75%.

This implementation remains separate from the existing general FOCUS ingestion and data-quality pipeline.
