# FinOpsFlow â€“ Multi-Cloud Parquet Performance Benchmark Report

## 1. Objective

The objective of this benchmark is to evaluate the performance and storage efficiency of Parquet compared with CSV for large-scale analytical queries across Azure and AWS billing datasets.

The benchmark evaluates:

- CSV-to-Parquet conversion.
- Dataset schema and row-count validation.
- Total billed-cost validation.
- Query execution performance.
- Storage reduction achieved through Parquet compression.

## 2. Environment

| Component | Version / Details |
|---|---|
| Operating System | Windows 11 |
| Python | 3.13.7 |
| DuckDB | 2.0.1 |
| Pandas | 3.1.2 |
| NumPy | 2.5.5 |
| Processor | Intel64 Family 6 Model 154 Stepping 4 |
| Logical CPU Count | 12 |
| Parquet Compression | ZSTD |

## 3. Dataset Details

Both datasets contain 1,000,000 billing records.

| Dataset | CSV File | Parquet File | CSV Size | Parquet Size |
|---|---|---|---:|---:|
| Azure | `data/azure/generated_azure_billing_1m.csv` | `data/azure/generated_azure_billing_1m.parquet` | 146.22 MB | 16.44 MB |
| AWS | `data/aws/aws_cur_mock.csv` | `data/aws/aws_cur_mock.parquet` | 169.27 MB | 15.65 MB |

**Azure dataset:** This is a synthetic billing dataset generated for benchmarking. It contains 1,000,000 records and 12 columns.

**AWS dataset:** The existing AWS CUR mock CSV and Parquet files were reused for this benchmark. The original AWS ingestion files were preserved.

## 4. Benchmark Methodology

The benchmark uses DuckDB to execute analytical queries against CSV and Parquet files.

- One warm-up run.
- Five measured repetitions per query.
- Average execution time calculated in seconds.
- Four analytical queries:
  1. Service-wise Cost
  2. Account-wise Cost
  3. Region-wise Cost
  4. Monthly Cost

The benchmark validates query results between CSV and Parquet to ensure that both formats return matching results.

For Azure, the Parquet file is freshly generated from the synthetic CSV before validation and benchmarking. For AWS, the existing Parquet file is reused.

## 5. Azure Benchmark Results

**Dataset:** Synthetic Azure billing data
**CSV:** `data/azure/generated_azure_billing_1m.csv`
**Parquet:** `data/azure/generated_azure_billing_1m.parquet`

| Metric | Result |
|---|---:|
| CSV Rows | 1,000,000 |
| Parquet Rows | 1,000,000 |
| Total Billed Cost (CSV) | 125,178,992.0292 |
| Total Billed Cost (Parquet) | 125,178,992.0292 |
| CSV Size | 146.22 MB |
| Parquet Size | 16.44 MB |
| Conversion Time | 0.9555 seconds |
| Storage Reduction | 88.75% |

### Azure Query Performance

| Query | CSV Average (s) | Parquet Average (s) | Result |
|---|---:|---:|---|
| Service-wise Cost | 0.227865 | 0.017395 | PASS |
| Account-wise Cost | 0.219410 | 0.016167 | PASS |
| Region-wise Cost | 0.207028 | 0.015904 | PASS |
| Monthly Cost | 0.212148 | 0.026461 | PASS |

**Azure Validation:** PASS

- Schema validation passed.
- Row counts matched.
- Total billed costs matched within the configured tolerance.
- Minimum 1-million-row requirement passed.
- All four analytical query results matched.

## 6. AWS Benchmark Results

**Dataset:** Existing AWS CUR mock billing data
**CSV:** `data/aws/aws_cur_mock.csv`
**Parquet:** `data/aws/aws_cur_mock.parquet`

| Metric | Result |
|---|---:|
| CSV Rows | 1,000,000 |
| Parquet Rows | 1,000,000 |
| Total Billed Cost (CSV) | 19,495,631.614647 |
| Total Billed Cost (Parquet) | 19,495,631.614647 |
| CSV Size | 169.27 MB |
| Parquet Size | 15.65 MB |
| Conversion Time | Not measured in this run; existing Parquet reused |
| Storage Reduction | 90.75% |

### AWS Query Performance

| Query | CSV Average (s) | Parquet Average (s) | Result |
|---|---:|---:|---|
| Service-wise Cost | 0.223439 | 0.016311 | PASS |
| Account-wise Cost | 0.235022 | 0.016416 | PASS |
| Region-wise Cost | 0.223166 | 0.016542 | PASS |
| Monthly Cost | 0.248850 | 0.025206 | PASS |

**AWS Validation:** PASS

- Schema validation passed.
- Row counts matched.
- Total billed costs matched within the configured tolerance.
- Minimum 1-million-row requirement passed.
- All four analytical query results matched.
- Existing AWS CSV and Parquet ingestion files were preserved.

## 7. Validation Summary

| Validation | Azure | AWS |
|---|---|---|
| CSV Schema | PASS | PASS |
| Parquet Schema | PASS | PASS |
| Row Count Match | PASS | PASS |
| Total Billed Cost Match | PASS | PASS |
| Minimum 1 Million Rows | PASS | PASS |
| Service-wise Query | PASS | PASS |
| Account-wise Query | PASS | PASS |
| Region-wise Query | PASS | PASS |
| Monthly Query | PASS | PASS |
| Overall Status | PASS | PASS |

## 8. Azure Synthetic Dataset Generation

The Azure benchmark dataset is generated using:

`src/generate_azure_billing.py`

Example command:

```bash
python src/generate_azure_billing.py --rows 1000000 --seed 42 --output data/azure/generated_azure_billing_1m.csv
```

The fixed seed makes the synthetic dataset reproducible.

The generated Azure CSV is converted into Parquet before validation and benchmarking. The generated files are kept separate from the original `azure_billing_1m.csv` dataset.

## 9. Output Files

The benchmark script generates:

- `results/multi_cloud_benchmark_results.csv`
- `results/multi_cloud_validation_summary.json`

These files contain the benchmark timings and validation results.

## 10. Conclusion

The benchmark demonstrates that Parquet provides significant storage savings and faster analytical query execution compared with CSV for both Azure and AWS datasets.

- Azure achieved 88.75% storage reduction.
- AWS achieved 90.75% storage reduction.
- All four analytical queries passed result validation for both datasets.
- Both datasets passed schema, row-count, and total billed-cost validation.

The results show that Parquet is an effective format for large-scale cloud billing analytics.

**Final Status: Azure PASS | AWS PASS**
