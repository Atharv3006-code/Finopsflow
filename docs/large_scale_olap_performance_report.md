
# Large-Scale OLAP Performance Benchmark Report

## 1. Objective

To compare CSV and Parquet storage formats using DuckDB on large-scale cloud billing datasets from Azure and AWS.

The benchmark measures:
- File size and storage reduction
- CSV-to-Parquet conversion time
- OLAP query execution time
- Result consistency between CSV and Parquet

## 2. Dataset Details

### Azure Dataset

| Property | Value |
|---|---|
| Dataset | Azure Billing |
| File | data/azure/azure_billing_1m.csv |
| Records | 1,000,000 |
| Columns | 12 |
| CSV Size | 275.56 MB |
| Parquet Size | 21.15 MB |
| Compression | ZSTD |
| Query Engine | DuckDB |

### AWS Dataset

| Property | Value |
|---|---|
| Dataset | AWS CUR Mock |
| File | data/aws/aws_cur_mock.csv |
| Records | 1,000,000 |
| Columns | 13 |
| CSV Size | 169.27 MB |
| Parquet Size | 15.65 MB |
| Compression | ZSTD |
| Query Engine | DuckDB |

## 3. Conversion Performance

### Azure

| Metric | Result |
|---|---:|
| Conversion Time | 4.4057 seconds |
| CSV Size | 275.56 MB |
| Parquet Size | 21.15 MB |
| Storage Reduction | 92.33% |

### AWS

| Metric | Result |
|---|---:|
| Conversion Time | 1.0549 seconds |
| CSV Size | 169.27 MB |
| Parquet Size | 15.65 MB |
| Storage Reduction | 90.75% |

## 4. OLAP Query Performance

### Azure

| Query | CSV (s) | Parquet (s) |
|---|---:|---:|
| Service-wise Cost | 0.593881 | 0.029658 |
| Account-wise Cost | 0.408228 | 0.020889 |
| Region-wise Cost | 0.429571 | 0.023772 |
| Monthly Cost | 0.424333 | 0.034625 |

### AWS

| Query | CSV (s) | Parquet (s) |
|---|---:|---:|
| Service-wise Cost | 0.345861 | 0.020748 |
| Account-wise Cost | 0.328104 | 0.020704 |
| Region-wise Cost | 0.343742 | 0.018334 |
| Monthly Cost | 0.357743 | 0.027717 |

Five repetitions were configured for each query, with the reported execution times representing the benchmark averages.

## 5. Result Validation

| Validation | Azure | AWS |
|---|---|---|
| CSV row count | 1,000,000 | 1,000,000 |
| Parquet row count | 1,000,000 | 1,000,000 |
| Service-wise results | PASS | PASS |
| Account-wise results | PASS | PASS |
| Region-wise results | PASS | PASS |
| Monthly results | PASS | PASS |

All eight query comparisons returned matching results between CSV and Parquet.

Both datasets passed row-count validation.

## 6. Output Files

- Benchmark script: `src/multi_cloud_parquet_benchmark.py`
- Benchmark results: `results/multi_cloud_benchmark_results.csv`
- Azure CSV: `data/azure/azure_billing_1m.csv`
- Azure Parquet: `data/azure/azure_billing_1m.parquet`
- AWS CSV: `data/aws/aws_cur_mock.csv`
- AWS Parquet: `data/aws/aws_cur_mock.parquet`

## 7. Conclusion

The large-scale OLAP benchmark was successfully completed for both Azure and AWS datasets, each containing 1 million records.

Parquet achieved a storage reduction of 92.33% for Azure and 90.75% for AWS compared with CSV.

Parquet also demonstrated faster query execution across all four tested OLAP queries for both datasets.

All row-count and query-result consistency validations passed.

The results demonstrate the storage and query performance benefits of using compressed Parquet files with DuckDB for large-scale multi-cloud billing analytics.