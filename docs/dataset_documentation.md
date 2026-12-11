# FinOpsFlow – Dataset Documentation

## 1. Dataset Overview

- **Project:** FinOpsFlow – Cloud Cost Intelligence & Unit Economics Engine
- **Dataset:** FOCUS Sample Billing Dataset
- **File:** `focus_sample_100000_data.csv`
- **Total Records:** 100,000
- **Total Columns:** 45
- **Dataset Format:** CSV
- **Dataset Size:** Approximately 75.3 MB

## 2. Cloud Provider Distribution

| Provider | Records |
|---|---:|
| AWS | 94,351 |
| Microsoft | 4,964 |
| Oracle | 683 |
| Google Cloud | 2 |
| **Total** | **100,000** |

The dataset is heavily dominated by AWS records.

## 3. Dataset Statistics

| Metric | Value |
|---|---:|
| Total Records | 100,000 |
| Total Columns | 45 |
| Duplicate Records | 0 |
| Unique Cloud Providers | 4 |
| Unique Services | 97 |
| Unique Non-null Resource IDs | 44,603 |

## 4. Missing Value Analysis

| Column | Missing Values |
|---|---:|
| ProviderName | 0 |
| BilledCost | 0 |
| EffectiveCost | 0 |
| ConsumedQuantity | 291 |
| BillingCurrency | 4 |
| ServiceName | 0 |
| BillingPeriodStart | 0 |
| BillingPeriodEnd | 0 |
| RegionName | 400 |
| ResourceId | 8,455 |

## 5. Important Business Columns

- `ProviderName`: Cloud provider identification.
- `BilledCost`: Billed cloud expenditure.
- `EffectiveCost`: Effective cloud expenditure.
- `ConsumedQuantity`: Actual consumed quantity.
- `ServiceName`: Cloud service identification.
- `BillingPeriodStart`: Start of billing period.
- `BillingPeriodEnd`: End of billing period.
- `RegionName`: Cloud resource region.
- `ResourceId`: Resource identification.
- `PricingCategory`: Pricing model classification.
- `CommitmentDiscountCategory`: Commitment discount classification.

## 6. Data Quality Observations

- No duplicate records were identified.
- ProviderName, BilledCost, EffectiveCost and ServiceName contain no missing values.
- Missing values are present in ConsumedQuantity, BillingCurrency, RegionName and ResourceId.
- AWS contributes the majority of billing records.
- Missing resource identifiers will be investigated before cleaning.
- Original dataset will be preserved without modification.

## 7. Planned Data Cleaning Strategy

1. Investigate missing values in important billing columns.
2. Validate billing currency values.
3. Investigate missing usage quantities.
4. Preserve missing region and resource identifiers where their absence is legitimate.
5. Standardize data types and billing date fields.
6. Save the cleaned dataset separately from the original raw dataset.

## 8. Project Relevance

This dataset will be used to develop the FinOpsFlow cloud cost intelligence pipeline, including billing data ingestion, data cleaning, cloud cost analysis, resource-level analysis, and dashboard development.
