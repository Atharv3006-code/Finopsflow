# CSV vs Parquet Performance Benchmark Report

## 1. Objective

The objective is to compare CSV and Parquet formats for cloud billing data storage and analytical query performance using DuckDB.

## 2. Dataset Information

- Dataset: `data/raw/focus_sample_100000_data.csv`
- Total records: 100,000
- Total columns: 44
- Database engine: DuckDB
- Parquet compression: ZSTD


## 3. CSV to Parquet Conversion

- Conversion time: 0.6964 seconds
- Output file: `data/billing.parquet`
- Parquet compression: ZSTD
- Conversion status: Successful

## 4. Dataset Verification

| Verification | CSV | Parquet | Status |
|---|---:|---:|---|
| Row count | 100,000 | 100,000 | PASS |
| Column count | 44 | 44 | PASS |
| Column names and order | Match | Match | PASS |
| Actual data values | Match | Match | PASS |

**Final verification: PASSED**

## 5. File Size Comparison

| Format | File Size |
|---|---:|
| CSV | 71.82 MB |
| Parquet | 4.11 MB |

**File size reduction: 94.27%**

## 6. OLAP Query Performance

Average execution time from five repetitions:

| Query | CSV (sec) | Parquet (sec) |
|---|---:|---:|
| Provider-wise Cost | 0.222124 | 0.005316 |
| Service-wise Cost | 0.235471 | 0.007130 |
| Region-wise Cost | 0.217183 | 0.005388 |
| Billing Currency Analysis | 0.190909 | 0.004214 |

## 7. Key Findings

1. CSV was successfully converted into Parquet using ZSTD compression.
2. Both formats contain 100,000 rows and 44 columns.
3. Column names, column order and all data values match.
4. Parquet reduced file size by 94.27%.
5. Parquet queries were faster in all four benchmark tests.
6. Parquet is useful for compact storage and analytical workloads.

## 8. Benchmark Limitations

- Results are based on a single 100,000-row billing dataset.
- Queries were executed using DuckDB on the same system.
- Results may vary depending on hardware, memory, storage and system load.
- Only five repetitions were performed for each analytical query.
- The benchmark covers four analytical queries and may not represent all real-world workloads.
- Query execution times may be affected by caching and system conditions.
- The results should not be considered universal performance guarantees.

## 9. Conclusion

The benchmark shows that Parquet with ZSTD compression provides better storage efficiency and faster analytical query execution than CSV for the tested cloud billing dataset. Full data verification also confirmed that the conversion preserved the row counts, column names, column order and actual data values.
