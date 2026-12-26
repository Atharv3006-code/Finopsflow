# Azure-to-FOCUS Column Mapping

## 1. Objective

To establish a mapping between the Azure synthetic billing dataset and standardized FOCUS columns for cloud billing normalization and integration.

## 2. Source Dataset

- File: azure_billing_1m.csv
- Records: 1,000,000
- Source columns: 12
- Provider: Microsoft
- Billing currency: USD

## 3. Azure-to-FOCUS Mapping

| Azure Source Column | FOCUS Target Column | Transformation |
|---|---|---|
| BillingAccountId | BillingAccountId | Direct |
| SubAccountId | SubAccountId | Direct |
| ProviderName | ProviderName | Direct |
| ServiceName | ServiceName | Direct |
| ResourceId | ResourceId | Direct |
| Region | RegionName | Rename |
| UsageQuantity | ConsumedQuantity | Rename |
| UsageUnit | ConsumedUnit | Rename |
| BillingCurrency | BillingCurrency | Direct |
| BilledCost | BilledCost | Direct |
| ChargePeriodStart | ChargePeriodStart | Timestamp conversion |
| ChargePeriodEnd | ChargePeriodEnd | Timestamp conversion |

## 4. Transformation Requirements

### 4.1 Region Mapping

Source: Region  
Target: RegionName

### 4.2 Usage Quantity Mapping

Source: UsageQuantity  
Target: ConsumedQuantity

### 4.3 Usage Unit Mapping

Source: UsageUnit  
Target: ConsumedUnit

### 4.4 Charge Period Conversion

ChargePeriodStart and ChargePeriodEnd must be converted from string values into timestamp-compatible data types.

### 4.5 Cost Mapping

BilledCost is preserved as the source billed cost.

## 5. Additional FOCUS Fields

| FOCUS Column | Handling |
|---|---|
| EffectiveCost | Requires cost derivation and documented assumptions |
| ServiceCategory | Requires service classification |
| ChargeCategory | Requires charge classification |
| BillingAccountName | Not available in source |
| SubAccountName | Not available in source |
| RegionId | Not available in source |

## 6. EffectiveCost Mapping

EffectiveCost must follow a consistent definition across AWS and Azure.

It should account for applicable cost adjustments and commitment amortization where present.

For a confirmed usage-only synthetic dataset without adjustments, BilledCost may be used as EffectiveCost under a documented assumption.

## 7. Normalization Requirements

1. Apply the identified source-to-target column mappings.
2. Convert charge period columns to timestamp types.
3. Preserve account and resource identifiers.
4. Maintain numeric precision for cost and usage fields.
5. Preserve billing currency.
6. Identify and document unavailable FOCUS fields.
7. Apply consistent EffectiveCost logic across cloud providers.

## 8. Conclusion

The mapping establishes the source-to-target structure for Azure FOCUS normalization. It identifies direct mappings, column renaming, timestamp conversion and additional fields requiring derivation. This mapping will support the next implementation stage and future unified AWS and Azure billing integration.