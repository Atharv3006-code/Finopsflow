# CSV vs Parquet Performance Benchmark Report

## 1. Objective

The objective is to compare CSV and Parquet formats for cloud billing data storage and analytical query performance using DuckDB.

## 2. Dataset Information

- Dataset: `data/billing.csv`
- Total records: 100,000
- Total columns: 44
- Database engine: DuckDB
- Parquet compression: ZSTD

## 3. CSV to Parquet Conversion

- Conversion time: 0.7269 seconds
- Output file: `data/billing.parquet`
- Conversion status: Successful

## 4. Dataset Verification

| Verification | CSV | Parquet | Status |
|---|---:|---:|---|
| Row count | 100,000 | 100,000 | PASS |
| Column count | 44 | 44 | PASS |

## 5. File Size Comparison

| Format | File Size |
|---|---:|
| CSV | 59.64 MB |
| Parquet | 3.89 MB |

**File size reduction: 93.48%**

## 6. OLAP Query Performance

Average execution time from five repetitions:

| Analytical Query | CSV (seconds) | Parquet (seconds) |
|---|---:|---:|
| Provider-wise Cost | 0.211274 | 0.005886 |
| Service-wise Cost | 0.234007 | 0.007147 |
| Region-wise Cost | 0.217689 | 0.008038 |
| Billing Currency Analysis | 0.210685 | 0.005694 |

## 7. Key Findings

1. CSV was successfully converted into Parquet.
2. Both formats contain 100,000 rows and 44 columns.
3. Parquet reduced file size by 93.48%.
4. Parquet queries were faster in all four benchmark tests.
5. Parquet is useful for compact storage and analytical workloads.

## 8. Benchmark Limitations

- Results are based on a single 100,000-row billing dataset.
- Queries were executed using DuckDB on the same system.
- Results may vary depending on hardware, memory, storage and system load.
- Only five repetitions were performed for each analytical query.
- The benchmark covers four analytical queries and may not represent all real-world workloads.
- Query execution times may be affected by caching and system conditions.
- The results should not be considered universal performance guarantees.

## 9. Conclusion

The benchmark shows that Parquet with ZSTD compression provides better storage efficiency and faster analytical query execution than CSV for the tested cloud billing dataset.