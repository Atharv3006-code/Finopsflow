
# Large-Scale OLAP Performance Benchmark Report

## 1. Objective

To compare CSV and Parquet storage formats using DuckDB on large-scale cloud billing data.

The benchmark measures:
- File size and storage reduction
- CSV-to-Parquet conversion time
- Query execution time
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

## 3. Conversion Performance

| Metric | Result |
|---|---:|
| CSV-to-Parquet Conversion Time | 2.3245 seconds |
| CSV Size | 275.56 MB |
| Parquet Size | 21.15 MB |
| Storage Reduction | 92.33% |

## 4. OLAP Query Performance

Five repetitions were performed for each query.

| Query | CSV Average (s) | Parquet Average (s) |
|---|---:|---:|
| Service-wise Cost | 0.610987 | 0.027401 |
| Account-wise Cost | 0.428528 | 0.026510 |
| Region-wise Cost | 0.428055 | 0.027206 |
| Monthly Cost | 0.478207 | 0.033279 |

## 5. Result Validation

| Validation | Status |
|---|---|
| CSV row count | 1,000,000 |
| Parquet row count | 1,000,000 |
| Service-wise results | PASS |
| Account-wise results | PASS |
| Region-wise results | PASS |
| Monthly results | PASS |

All four query comparisons returned matching results between CSV and Parquet.

## 6. AWS Dataset Status

AWS benchmarking is pending.

The updated AWS dataset containing at least 1 million records has not yet been received.

The existing 10,000-record dataset is not included in the large-scale benchmark.

## 7. Output Files

- Benchmark script: `src/multi_cloud_parquet_benchmark.py`
- Benchmark results: `results/multi_cloud_benchmark_results.csv`
- Azure CSV: `data/azure/azure_billing_1m.csv`
- Azure Parquet: `data/azure/azure_billing_1m.parquet`

## 8. Conclusion

The Azure benchmark shows that Parquet reduced storage requirements by 92.33% compared with CSV.

Parquet also achieved faster query execution across all four tested OLAP queries.

CSV and Parquet query results matched successfully.

The AWS benchmark and final multi-cloud comparison will be completed after receiving the updated AWS dataset.
