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



Day2--Updation 
# FinOpsFlow – Day 2 SQL Validation

## Dataset inspected

- File: `billing.csv`
- Rows: **100,000**
- Columns: **44**
- `BilledCost` NULL values: **0**
- Billing currency: USD on 99,996 rows; NULL on 4 rows.
- Overall `BilledCost` total: **$1,426.9223587306**

>
## 1. Top 10 services by expenditure

```sql
SELECT
    ServiceName,
    SUM(BilledCost) AS total_expenditure
FROM billing
GROUP BY ServiceName
ORDER BY total_expenditure DESC
LIMIT 10;
```

| ServiceName | BilledCost (USD) |
|---|---:|
| Amazon Elastic Compute Cloud | 593.438674 |
| Virtual Machines | 168.243092 |
| Azure SQL Database | 149.038181 |
| SQL Database | 108.727350 |
| Amazon Relational Database Service | 65.514690 |
| Datadog | 40.982400 |
| Azure App Service | 35.978481 |
| AmazonCloudWatch | 33.489926 |
| Azure Synapse Analytics | 30.245704 |
| Amazon Virtual Private Cloud | 23.146970 |

## 2. Top 10 subaccounts by expenditure

```sql
SELECT
    SubAccountName,
    SUM(BilledCost) AS total_expenditure
FROM billing
GROUP BY SubAccountName
ORDER BY total_expenditure DESC
LIMIT 10;
```

| SubAccountName | BilledCost (USD) |
|---|---:|
| Atlas Orion | 431.171460 |
| Horizon Eclipse | 294.852352 |
| Orion Zenith | 170.310189 |
| Orion Pioneer | 156.480649 |
| Odyssey Horizon | 74.750601 |
| Pioneer Voyager | 48.379205 |
| Nimbus Orion | 35.802279 |
| Orion Odyssey | 29.055289 |
| Apollo Eclipse | 18.251537 |
| Pioneer Nimbus | 13.256831 |

## 3. Provider-wise expenditure

```sql
SELECT
    ProviderName,
    SUM(BilledCost) AS total_expenditure
FROM billing
GROUP BY ProviderName
ORDER BY total_expenditure DESC;
```

| ProviderName | BilledCost (USD) |
|---|---:|
| AWS | 833.612324 |
| Microsoft | 567.210359 |
| Oracle | 26.083203 |
| Google Cloud | 0.016473 |

Provider-wise sum of groups: **$1,426.9223587306**  
Rounded provider rows (2 decimals): **$1,426.92**

## 4. Charge-category expenditure

### Values exactly as stored

```sql
SELECT
    ChargeCategory,
    SUM(BilledCost) AS total_expenditure
FROM billing
GROUP BY ChargeCategory
ORDER BY total_expenditure DESC;
```

| ChargeCategory (as stored) | BilledCost (USD) |
|---|---:|
| Usage | 2,614.374352 |
| Adjustment | 6.666813 |
| Purchase | 2.318000 |
| usage | 0.016473 |
| Tax | 0.000000 |
| Credit | -1,196.453278 |

Raw category group sum: **$1,426.9223587306**

### Normalized category values

The dataset stores both `Usage` and `usage`. These are separate groups in a case-sensitive grouping. Normalizing with `LOWER(TRIM(...))` combines them:

```sql
SELECT
    LOWER(TRIM(ChargeCategory)) AS normalized_charge_category,
    SUM(BilledCost) AS total_expenditure
FROM billing
GROUP BY LOWER(TRIM(ChargeCategory))
ORDER BY total_expenditure DESC;
```

| ChargeCategory (trimmed, lowercase) | BilledCost (USD) |
|---|---:|
| usage | 2,614.390825 |
| adjustment | 6.666813 |
| purchase | 2.318000 |
| tax | 0.000000 |
| credit | -1,196.453278 |

Normalized category group sum: **$1,426.9223587306**  
Rounded normalized category rows (2 decimals): **$1,426.93**

## 5. Investigation of the $0.01 difference

**Finding:** The provider-wise and charge-category groupings reconcile before rounding:

- Overall `SUM(BilledCost)`: **$1,426.9223587306**
- Sum of provider groups: **$1,426.9223587306**
- Sum of raw charge-category groups: **$1,426.9223587306**
- Sum of normalized charge-category groups: **$1,426.9223587306**

The totals are equal at full precision (any machine-level floating-point residue is below the displayed precision). However, summing individually rounded groups produces:

- Provider groups rounded to 2 decimals: **$1,426.92**
- Normalized charge-category groups rounded to 2 decimals: **$1,426.93**

This is the reported **$0.01** difference. It is a rounding effect from adding rounded group values, not a missing or duplicated `BilledCost` amount. For reconciliation, compare unrounded sums first and round only the final presentation total.

A second data-quality observation: `ChargeCategory` contains both `Usage` and lowercase `usage`. The lowercase `usage` group totals **$0.016473** and is associated with the Google Cloud provider in this dataset. Preserve the raw value for auditability; use normalized values only when a case-insensitive category analysis is intended.

## 6. NULL-value checks

### Relevant billing columns

| Column | NULL count |
|---|---:|
| BilledCost | 0 |
| ProviderName | 0 |
| ServiceName | 0 |
| SubAccountName | 2 |
| ChargeCategory | 0 |
| BillingCurrency | 4 |

DuckDB query:

```sql
SELECT
    COUNT(*) - COUNT(BilledCost) AS billedcost_nulls,
    COUNT(*) - COUNT(ProviderName) AS providername_nulls,
    COUNT(*) - COUNT(ServiceName) AS servicename_nulls,
    COUNT(*) - COUNT(SubAccountName) AS subaccountname_nulls,
    COUNT(*) - COUNT(ChargeCategory) AS chargecategory_nulls,
    COUNT(*) - COUNT(BillingCurrency) AS billingcurrency_nulls
FROM billing;
```
SELECT BillingCurrency, COUNT(*)
FROM billing
GROUP BY BillingCurrency;
### All columns with at least one NULL

| Column | NULL count |
|---|---:|
| AvailabilityZone | 89,370 |
| BillingAccountName | 685 |
| BillingCurrency | 4 |
| ChargeClass | 100,000 |
| ChargeDescription | 1 |
| ChargeFrequency | 2 |
| CommitmentDiscountCategory | 99,757 |
| CommitmentDiscountId | 99,757 |
| CommitmentDiscountName | 99,985 |
| CommitmentDiscountStatus | 99,757 |
| CommitmentDiscountType | 99,757 |
| ConsumedQuantity | 291 |
| ConsumedUnit | 291 |
| ContractedCost | 683 |
| ContractedUnitPrice | 689 |
| InvoiceIssuerName | 2 |
| ListCost | 6 |
| ListUnitPrice | 108 |
| PricingCategory | 683 |
| PricingQuantity | 6 |
| PricingUnit | 6 |
| PublisherName | 12 |
| RegionId | 689 |
| RegionName | 400 |
| ResourceId | 8,455 |
| ResourceName | 95,036 |
| ResourceType | 79,858 |
| ServiceCategory | 27 |
| SkuId | 7 |
| SkuPriceId | 971 |
| SubAccountId | 1 |
| SubAccountName | 2 |
| Tags | 31,342 |

Important: `SubAccountName` has 2 NULL rows. They are excluded from the named top-10 subaccount list by the default `GROUP BY` ordering only if the NULL group falls outside the top ten; inspect the full grouped output if you need to report the unnamed-account amount. `BillingCurrency` has 4 NULL rows. `BilledCost`, `ProviderName`, `ServiceName`, and `ChargeCategory` have no NULLs.

## 7. Aggregation consistency check

```sql
SELECT
    COUNT(*) AS row_count,
    SUM(BilledCost) AS overall_billed_cost,
    (SELECT SUM(provider_total)
     FROM (
         SELECT SUM(BilledCost) AS provider_total
         FROM billing
         GROUP BY ProviderName
     )) AS sum_of_provider_groups,
    (SELECT SUM(category_total)
     FROM (
         SELECT SUM(BilledCost) AS category_total
         FROM billing
         GROUP BY ChargeCategory
     )) AS sum_of_charge_category_groups
FROM billing;
```

**Validation result:** row count is 100,000; overall, provider-grouped, and charge-category-grouped `BilledCost` totals all reconcile to **$1,426.9223587306** before rounding.

## 8. Findings / observations

1. The CSV contains 100,000 rows and 44 columns.
2. `BilledCost` has zero NULL values.
3. The top 10 services and top 10 named subaccounts are listed above.
4. Provider-wise and charge-category-wise aggregations reconcile at full precision.
5. The displayed $0.01 discrepancy is caused by summing separately rounded group totals.
6. `ChargeCategory` has inconsistent capitalization (`Usage` and `usage`); normalize only for case-insensitive reporting.
7. There are 2 NULL `SubAccountName` values and 4 NULL `BillingCurrency` values. Other NULLs are listed in the full-column check above.

## 9. Completion checklist

- [x] Top 10 service-wise expenditure results added.
- [x] Top 10 subaccount results added.
- [x] Provider-wise vs charge-category difference investigated.
- [x] Relevant billing-column NULL checks completed.
- [x] Aggregation consistency verified against the uploaded CSV.
- [ ] Run the SQL statements against the team's DuckDB database and confirm the results match.
- [ ] Commit and push `sql_validation.md` to `Vishnu-branch`.
- [ ] Share the Git commit link with the team.

