# FinOpsFlow – Multi-Cloud Parquet Performance Benchmark Report

## 1. Objective

Evaluate CSV and Parquet performance for Azure and AWS billing datasets using DuckDB. Validate row counts, total billing costs, query results, and storage reduction.

## 2. Environment

| Component | Details |
|---|---|
| Operating System | Windows 11 |
| Python | 3.13.7 |
| DuckDB | 2.0.1 |
| Pandas | 3.1.2 |
| NumPy | 2.5.5 |
| Processor | Intel64 Family 6 Model 154 Stepping 4, GenuineIntel |
| Logical CPU Count | 12 |
| Parquet Compression | ZSTD |

## 3. Dataset Details

| Dataset | Rows | Columns | CSV Size (MB) | Parquet Size (MB) |
|---|---:|---:|---:|---:|
| Azure | 1,000,000 | 12 | 275.56 | 21.15 |
| AWS | 1,000,000 | 13 | 169.27 | 15.65 |

## 4. Benchmark Methodology

- One warm-up run was performed before measurements.
- Five measured repetitions were performed for each query and file format.
- Four analytical queries were tested:
  1. Service-wise Cost
  2. Account-wise Cost
  3. Region-wise Cost
  4. Monthly Cost
- CSV and Parquet query results were compared.
- Row counts and total billing costs were validated.
- Parquet conversion time and storage reduction were measured.

## 5. Azure Benchmark Results

**Dataset:** `data/azure/azure_billing_1m.csv`

| Metric | Result |
|---|---:|
| CSV Rows | 1,000,000 |
| Parquet Rows | 1,000,000 |
| Total Billed Cost | 4,463,133.0793 |
| CSV Size | 275.56 MB |
| Parquet Size | 21.15 MB |
| Conversion Time | 1.5718 seconds |
| Storage Reduction | 92.33% |

### Azure Query Performance

| Query | CSV Average (seconds) | Parquet Average (seconds) | Validation |
|---|---:|---:|---|
| Service-wise Cost | 0.479181 | 0.027431 | PASS |
| Account-wise Cost | 0.358635 | 0.032240 | PASS |
| Region-wise Cost | 0.384864 | 0.018631 | PASS |
| Monthly Cost | 0.385990 | 0.033693 | PASS |

**Azure Benchmark Status: PASS**

## 6. AWS Benchmark Results

**Dataset:** `data/aws/aws_cur_mock.csv`

| Metric | Result |
|---|---:|
| CSV Rows | 1,000,000 |
| Parquet Rows | 1,000,000 |
| Total Unblended Cost | 19,495,631.6146 |
| CSV Size | 169.27 MB |
| Parquet Size | 15.65 MB |
| Conversion Time | 1.0407 seconds |
| Storage Reduction | 90.75% |

### AWS Query Performance

| Query | CSV Average (seconds) | Parquet Average (seconds) | Validation |
|---|---:|---:|---|
| Service-wise Cost | 0.325309 | 0.019706 | PASS |
| Account-wise Cost | 0.331110 | 0.015783 | PASS |
| Region-wise Cost | 0.283495 | 0.017743 | PASS |
| Monthly Cost | 0.319886 | 0.027038 | PASS |

**AWS Benchmark Status: PASS**

## 7. Data Validation

| Validation | Azure | AWS |
|---|---|---|
| CSV row count matches Parquet | PASS | PASS |
| Total billing cost matches | PASS | PASS |
| Service-wise query results match | PASS | PASS |
| Account-wise query results match | PASS | PASS |
| Region-wise query results match | PASS | PASS |
| Monthly query results match | PASS | PASS |
| Minimum 1 million rows | PASS | PASS |

Small floating-point differences in aggregated totals are within the validation tolerance.

## 8. Azure Dataset Generation

A reproducible synthetic Azure billing dataset generator is available:

`src/generate_azure_billing.py`

Example command:

```bash
python src/generate_azure_billing.py --rows 1000000 --seed 42 --output data/azure/generated_azure_billing_1m.csv
```

The generator creates a deterministic, synthetic Azure-style dataset with the same 12-column schema.

**Note:** The generated dataset is separate from the original `azure_billing_1m.csv` benchmark input. Its values and