# SQL Query Validation Report – FinOpsFlow

## 1. Overview

The objective of this task is to validate SQL queries used for cloud billing cost analysis using DuckDB.

## 2. Database Validation

| Validation | Expected | Actual | Status |
|---|---:|---:|---|
| Total records | 100000 | 100000 | PASS |
| Total columns | 44 | 44 | PASS |
| SQL queries executed | 5 | 5 | PASS |

## 3. SQL Query Results

### Query 1: Total Billing Records
- Result: 100000
- Observation: The database contains the expected number of billing records.

### Query 2: Provider-wise Billing Cost
- AWS: 833.61
- Microsoft: 567.21
- Oracle: 26.08
- Google Cloud: 0.02
- Observation: AWS has the highest billing expenditure.

### Query 3: Service-wise Billing Expenditure
- Amazon Elastic Compute Cloud: 593.44
- Virtual Machines: 168.24
- Azure SQL Database: 149.04
- SQL Database: 108.73
- Amazon Relational Database Service: 65.51
- Observation: Amazon Elastic Compute Cloud has the highest service-wise expenditure.

### Query 4: Top 10 Subaccounts
- Atlas Orion: 431.17
- Horizon Eclipse: 294.85
- Orion Zenith: 170.31
- Orion Pioneer: 156.48
- Odyssey Horizon: 74.75
- Observation: Atlas Orion has the highest billing expenditure.

### Query 5: Charge Category Analysis
- USAGE: 2614.39
- ADJUSTMENT: 6.67
- PURCHASE: 2.32
- TAX: 0.00
- CREDIT: -1196.45
- Observation: USAGE contributes the highest positive billing cost, while CREDIT reduces the net billing amount.

## 4. Issues and Observations

- All five SQL queries executed successfully.
- The database contains 100,000 records and 44 columns.
- A 0.01 difference was observed between provider-wise and charge-category totals. Further investigation is required.
- The query outputs should be checked for NULL values and aggregation consistency.

## 5. Conclusion

The SQL validation process was successfully executed using DuckDB. The five queries returned the expected analytical outputs for provider-wise billing, service-wise expenditure, subaccount expenditure, and charge categories.