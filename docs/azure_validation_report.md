# Azure Billing Validation Report

## Source
- Dataset: `data/raw/focus_sample_100000_data.csv`
- Provider filter: Microsoft (Azure)
- No mock records generated.

## Validation Summary
- Source rows: 100,000
- Source columns: 44
- Azure rows extracted: 4,964
- Azure columns: 44
- Exact duplicate rows: 0
- Azure BilledCost NULL values: 0
- Azure total BilledCost: 567.210359
- DuckDB Azure rows: 4,964

## NULL Counts by Column

| Column | NULL Count |
|---|---:|
| ChargeClass | 4,964 |
| ChargeDescription | 1 |
| CommitmentDiscountCategory | 4,949 |
| CommitmentDiscountId | 4,949 |
| CommitmentDiscountName | 4,949 |
| CommitmentDiscountStatus | 4,949 |
| CommitmentDiscountType | 4,949 |
| PublisherName | 12 |
| SkuId | 1 |
| SubAccountId | 1 |
| Tags | 70 |

## Currency Distribution

| Currency | Records | Total BilledCost |
|---|---:|---:|
| USD | 4,964 | 567.210359 |

## Top 10 Azure Services by BilledCost

| Service | Total BilledCost |
|---|---:|
| Virtual Machines | 168.243092 |
| Azure SQL Database | 149.038181 |
| SQL Database | 108.727350 |
| Azure App Service | 35.978481 |
| Azure Synapse Analytics | 30.245704 |
| Microsoft.Fabric | 19.278404 |
| Storage Accounts | 17.464130 |
| Virtual Network | 13.085400 |
| Azure Load Testing | 10.000000 |
| Azure Monitor | 8.751238 |

## Notes
- Azure records are stored separately in `azure_billing`.
- The existing `billing_raw` table is not replaced.
- Duplicate detection uses complete-row equality.
- Review currency distribution before interpreting total cost.
