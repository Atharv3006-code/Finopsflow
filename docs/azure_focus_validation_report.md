# Azure FOCUS Normalization – Validation Report

**Team:** 58  
**Contributor:** Vishnu  
**Module:** Azure Billing Normalization  
**Dataset:** Synthetic Azure Billing Dataset

## 1. Objective

To normalize Azure billing data into a FOCUS-compatible structure and validate data quality, schema consistency, and financial fields.

## 2. Dataset Details

- Total records: 1,000,000
- Total columns: 13
- Cloud provider: Microsoft Azure
- Unique regions: 10
- Dataset type: Synthetic mock billing data

## 3. Normalization Fields

- BillingAccountId
- SubAccountId
- ProviderName
- ServiceName
- ResourceId
- RegionId
- ConsumedQuantity
- ConsumedUnit
- BillingCurrency
- BilledCost
- EffectiveCost
- ChargePeriodStart
- ChargePeriodEnd

## 4. Validation Results

| Test | Result |
|---|---:|
| Row count | 1,000,000 |
| Schema validation | PASS |
| Missing required columns | 0 |
| NULL values | 0 |
| Duplicate records | 0 |
| Provider validation | PASS |
| Numeric validation | PASS |
| Date validation | PASS |
| Region validation | PASS |

## 5. Financial Summary

- Total EffectiveCost: 4,463,133.0793
- Average EffectiveCost: 4.4631
- Minimum EffectiveCost: 0.0472
- Maximum EffectiveCost: 66.8416
- Negative cost records: 0

Amounts are expressed in the source billing currency.

## 6. Region Validation

Successfully identified 10 Azure regions, including East US, Central US, Southeast Asia, Australia East, Central India, UK South, West US, West Europe, and North Europe.

## 7. Conclusion

Azure FOCUS normalization validation completed successfully.

All eight automated validation checks passed. One million records were validated with no missing required fields, NULL values, duplicate records, invalid numeric values, or invalid date ranges.

**Overall Validation Status: PASS**

Detailed machine-readable results are available in `docs/azure_focus_validation_results.json`.
