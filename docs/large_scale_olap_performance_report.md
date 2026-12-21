# FinOpsFlow - Multi-Cloud Parquet Performance Benchmark Report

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
| Azure (Synthetic Mock) | `data/azure/generated_azure_billing_1m.csv` | `data/azure/generated_azure_billing_1m.parquet` | 146.22 MB | 16.44 MB |
| AWS (CUR Mock) | `data/aws/aws_cur_mock.csv` | `data/aws/aws_cur_mock.parquet` | 169.27 MB | 15.65 MB |

**Azure dataset:** Synthetic mock billing data generated specifically for benchmarking. It contains 1,000,000 records and 12 columns.

**AWS dataset:** AWS Cost and Usage Report (CUR) mock billing data containing 1,000,000 records and 13 columns.

The original AWS ingestion scripts and source CSV were preserved. The benchmark regenerated the Parquet file from the AWS CSV.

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

Both Azure and AWS Parquet files are freshly generated from their respective CSV files before validation and benchmarking.

The benchmark validates query results between CSV and Parquet to ensure that both formats return matching results.

Row counts are compared exactly, while total billed costs are compared using the configured floating-point tolerance.

## 5. Azure Benchmark Results

**Dataset:** Synthetic Azure billing mock data
**CSV:** `data/azure/generated_azure_billing_1m.csv`
**Parquet:** `data/azure/generated_azure_billing_1m.parquet`

| Metric | Result |
|---|---:|
| CSV Rows | 1,000,000 |
| Parquet Rows | 1,000,000 |
| CSV Total Billed Cost | 125,178,992.02920032 |
| Parquet Total Billed Cost | 125,178,992.02920079 |
| CSV Size | 146.22 MB |
| Parquet Size | 16.44 MB |
| Conversion Time | 1.6110 seconds |
| Storage Reduction | 88.75% |

### Azure Query Performance

| Query | CSV Average (s) | Parquet Average (s) | Result |
|---|---:|---:|---|
| Service-wise Cost | 0.266604 | 0.020803 | PASS |
| Account-wise Cost | 0.264488 | 0.018378 | PASS |
| Region-wise Cost | 0.270295 | 0.023472 | PASS |
| Monthly Cost | 0.302880 | 0.039646 | PASS |

**Azure Validation: PASS**

- Schema validation passed.
- CSV and Parquet row counts matched.
- Total billed costs matched within the configured tolerance.
- Minimum 1-million-row requirement passed.
- All four analytical query results matched.

## 6. AWS Benchmark Results

**Dataset:** AWS CUR mock billing data
**CSV:** `data/aws/aws_cur_mock.csv`
**Parquet:** `data/aws/aws_cur_mock.parquet`

| Metric | Result |
|---|---:|
| CSV Rows | 1,000,000 |
| Parquet Rows | 1,000,000 |
| CSV Total Billed Cost | 19,495,631.61464697 |
| Parquet Total Billed Cost | 19,495,631.61464696 |
| CSV Size | 169.27 MB |
| Parquet Size | 15.65 MB |
| Conversion Time | 1.1098 seconds |
| Storage Reduction | 90.75% |

### AWS Query Performance

| Query | CSV Average (s) | Parquet Average (s) | Result |
|---|---:|---:|---|
| Service-wise Cost | 0.283362 | 0.020211 | PASS |
| Account-wise Cost | 0.288539 | 0.017926 | PASS |
| Region-wise Cost | 0.302972 | 0.021282 | PASS |
| Monthly Cost | 0.350401 | 0.038840 | PASS |

**AWS Validation: PASS**

- Schema validation passed.
- CSV and Parquet row counts matched.
- Total billed costs matched within the configured tolerance.
- Minimum 1-million-row requirement passed.
- All four analytical query results matched.
- Original AWS ingestion scripts and source CSV were preserved.
- AWS Parquet was freshly regenerated from the source CSV.

## 7. Validation Summary

| Validation | Azure Synthetic Mock | AWS CUR Mock |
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

The Azure synthetic mock benchmark dataset is generated using:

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

The benchmark demonstrates that Parquet provides significant storage savings and faster analytical query execution compared with CSV for both Azure and AWS billing datasets.

- Azure synthetic mock data achieved 88.75% storage reduction.
- AWS CUR mock data achieved 90.75% storage reduction.
- Both datasets contained 1,000,000 records.
- Both Parquet files were freshly generated from their CSV sources.
- All four analytical queries passed result validation for both datasets.
- Both datasets passed schema, row-count, and total billed-cost validation.

The results show that Parquet is an effective format for large-scale cloud billing analytics.

**Final Status: Azure PASS | AWS PASS**
