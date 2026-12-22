# Azure Billing Column Analysis

## 1. Objective

To study the Azure billing dataset, understand its source columns, identify data types and evaluate the data required for FOCUS normalization.

## 2. Dataset Overview

- Dataset: azure_billing_1m.csv
- Total records: 1,000,000
- Total columns: 12
- Cloud provider: Microsoft
- Billing currency: USD
- File size: Approximately 289 MB

## 3. Source Column Analysis

| No. | Column Name | Data Type | Description |
|---|---|---|---|
| 1 | BillingAccountId | VARCHAR | Billing account identifier |
| 2 | SubAccountId | VARCHAR | Subscription/account identifier |
| 3 | ProviderName | VARCHAR | Cloud provider name |
| 4 | ServiceName | VARCHAR | Azure service name |
| 5 | ResourceId | VARCHAR | Resource identifier |
| 6 | Region | VARCHAR | Azure deployment region |
| 7 | UsageQuantity | DOUBLE | Resource usage quantity |
| 8 | UsageUnit | VARCHAR | Resource usage measurement unit |
| 9 | BillingCurrency | VARCHAR | Billing currency |
| 10 | BilledCost | DOUBLE | Billed resource cost |
| 11 | ChargePeriodStart | VARCHAR | Charge period start |
| 12 | ChargePeriodEnd | VARCHAR | Charge period end |

## 4. Data Quality Analysis

The complete dataset was checked for missing values and invalid numeric and date values.

| Validation | Result |
|---|---:|
| Total records | 1,000,000 |
| Total columns | 12 |
| NULL values | 0 |
| Invalid BilledCost values | 0 |
| Invalid UsageQuantity values | 0 |
| Invalid charge periods | 0 |

## 5. Dataset Observations

1. All records contain Microsoft as the provider.
2. All records use USD as billing currency.
3. The dataset contains 10 Azure regions.
4. Usage units include Hours, GB, 1M Executions and 100 RU/s Hours.
5. Resource-level identifiers are available.
6. Charge period columns require timestamp conversion during normalization.

## 6. FOCUS Normalization Requirements

- Map source columns to standardized FOCUS columns.
- Convert charge period columns to timestamp data types.
- Preserve account and resource identifiers.
- Map usage quantity and measurement units.
- Preserve billed cost and billing currency.
- Identify additional FOCUS fields that require derivation or are unavailable.

## 7. Conclusion

The Azure billing dataset contains one million records and 12 source columns. Initial data quality checks identified no missing values or invalid numeric and charge-period values. The dataset is suitable for proceeding to Azure-to-FOCUS column mapping and normalization development.