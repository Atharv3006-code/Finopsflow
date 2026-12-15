# FinOpsFlow - Billing Data Quality Report

**Generated:** 2026-12-15 18:02:56

## Dataset Overview

- Total records: 100,000
- Total columns: 44

## 1. Missing Values

| Column | Missing Values | Percentage |
|---|---:|---:|
| AvailabilityZone | 89370 | 89.37% |
| BilledCost | 0 | 0.00% |
| BillingAccountId | 0 | 0.00% |
| BillingAccountName | 685 | 0.69% |
| BillingCurrency | 4 | 0.00% |
| BillingPeriodEnd | 0 | 0.00% |
| BillingPeriodStart | 0 | 0.00% |
| ChargeCategory | 0 | 0.00% |
| ChargeClass | 100000 | 100.00% |
| ChargeDescription | 1 | 0.00% |
| ChargeFrequency | 2 | 0.00% |
| ChargePeriodEnd | 0 | 0.00% |
| ChargePeriodStart | 0 | 0.00% |
| CommitmentDiscountCategory | 99757 | 99.76% |
| CommitmentDiscountId | 99757 | 99.76% |
| CommitmentDiscountName | 99985 | 99.98% |
| CommitmentDiscountStatus | 99757 | 99.76% |
| CommitmentDiscountType | 99757 | 99.76% |
| ConsumedQuantity | 291 | 0.29% |
| ConsumedUnit | 291 | 0.29% |
| ContractedCost | 683 | 0.68% |
| ContractedUnitPrice | 689 | 0.69% |
| EffectiveCost | 0 | 0.00% |
| InvoiceIssuerName | 2 | 0.00% |
| ListCost | 6 | 0.01% |
| ListUnitPrice | 108 | 0.11% |
| PricingCategory | 683 | 0.68% |
| PricingQuantity | 6 | 0.01% |
| PricingUnit | 6 | 0.01% |
| ProviderName | 0 | 0.00% |
| PublisherName | 12 | 0.01% |
| RegionId | 689 | 0.69% |
| RegionName | 400 | 0.40% |
| ResourceId | 8455 | 8.46% |
| ResourceName | 95036 | 95.04% |
| ResourceType | 79858 | 79.86% |
| ServiceCategory | 27 | 0.03% |
| Id | 0 | 0.00% |
| ServiceName | 0 | 0.00% |
| SkuId | 7 | 0.01% |
| SkuPriceId | 971 | 0.97% |
| SubAccountId | 1 | 0.00% |
| SubAccountName | 2 | 0.00% |
| Tags | 31342 | 31.34% |

## 2. Duplicate Records

- Duplicate rows: **0**

## 3. Invalid Numeric Values

| Column | Invalid Values |
|---|---:|
| BilledCost | 0 |
| ConsumedQuantity | 0 |
| ContractedCost | 0 |
| ContractedUnitPrice | 0 |
| EffectiveCost | 0 |
| ListCost | 0 |
| PricingQuantity | 0 |

## 4. Invalid Date Values

| Column | Invalid Values |
|---|---:|
| BillingPeriodStart | 0 |
| BillingPeriodEnd | 0 |
| ChargePeriodStart | 0 |
| ChargePeriodEnd | 0 |

## 5. Invalid Date Ranges

| Date Comparison | Invalid Records |
|---|---:|
| BillingPeriodStart vs BillingPeriodEnd | 0 |
| ChargePeriodStart vs ChargePeriodEnd | 0 |

## 6. Quality Summary

- Total missing-value occurrences: 908,640
- Duplicate rows: 0
- Invalid numeric occurrences: 0
- Invalid date occurrences: 0
- Invalid date-range records: 0

Note: Missing-value counts represent occurrences across columns, not unique records.

Negative costs and quantities are not automatically classified as invalid because billing adjustments may legitimately contain negative values.

Date format used: DD-MM-YYYY HH:MM.