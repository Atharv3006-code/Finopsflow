\# FinOpsFlow – OLAP Performance Benchmark Report



\## 1. Objective



The objective is to compare CSV and Parquet formats for cloud billing data storage and analytical query performance using DuckDB.



\## 2. Dataset Information



\- Dataset: `billing.csv`

\- Total records: 100,000

\- Total columns: 44

\- Database engine: DuckDB

\- Parquet compression: ZSTD



\## 3. CSV to Parquet Conversion



\- Conversion time: 0.7269 seconds

\- Output file: `data/billing.parquet`

\- Conversion status: Successful



\## 4. Dataset Verification



| Verification | CSV | Parquet | Status |

|---|---:|---:|---|

| Row count | 100,000 | 100,000 | PASS |

| Column count | 44 | 44 | PASS |



\## 5. File Size Comparison



| Format | File Size |

|---|---:|

| CSV | 59.64 MB |

| Parquet | 3.89 MB |



\*\*File size reduction: 93.48%\*\*



\## 6. OLAP Query Performance



Average execution time from five repetitions:



| Analytical Query | CSV (seconds) | Parquet (seconds) |

|---|---:|---:|

| | Analytical Query | CSV (seconds) | Parquet (seconds) |

|---|---:|---:|

| Provider-wise Cost | 0.211274 | 0.005886 |

| Service-wise Cost | 0.234007 | 0.007147 |

| Region-wise Cost | 0.217689 | 0.008038 |

| Billing Currency Analysis | 0.210685 | 0.005694 |

\## 7. Key Findings



1\. CSV was successfully converted into Parquet.

2\. Both formats contain 100,000 rows and 44 columns.

3\. Parquet reduced file size by 93.48%.

4\. Parquet queries were faster in all four benchmark tests.

5\. Parquet is useful for compact storage and analytical workloads.



\## 8. Benchmark Limitations



\- Results are based on one 100,000-row dataset.

\- Queries were measured in the same DuckDB

