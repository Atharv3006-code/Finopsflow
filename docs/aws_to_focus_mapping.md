# AWS CUR to FOCUS 1.5 Column Mapping

## 1. Objective
This document defines the proposed mapping between the synthetic AWS Cost and Usage Report (CUR) dataset and the FinOps Open Cost and Usage Specification (FOCUS) 1.5 format.

## 2. Source Dataset
- Dataset: Synthetic AWS CUR
- Records: 1,000,000
- Source columns: 13
- Billing period: November 2026
- Data type: Synthetic / Mock

## 3. AWS-to-FOCUS Column Mapping

| AWS CUR Source Column | FOCUS Target Column | Mapping Logic | Status |
|---|---|---|---|
| bill/BillingPeriodStartDate | BillingPeriodStart | Convert to timestamp | Proposed |
| bill/BillingPeriodEndDate | BillingPeriodEnd | Convert to timestamp | Proposed |
| lineItem/UsageAccountId | SubAccountId | Map AWS usage account ID | Pending hierarchy confirmation |
| lineItem/ProductCode | ServiceName | Map service code to readable service name | Proposed |
| lineItem/LineItemType | ChargeCategory | Convert AWS line item type to FOCUS category | Proposed |
| lineItem/UsageAmount | ConsumedQuantity | Map numeric usage amount | Unit missing |
| lineItem/UnblendedCost | BilledCost | Map usage cost under synthetic-data assumptions | Conditional |
| lineItem/UnblendedCost | EffectiveCost | Map usage cost under synthetic-data assumptions | Conditional |
| product/region | RegionId | Preserve AWS region identifier | Proposed |
| lineItem/ResourceId | ResourceId | Preserve resource identifier | Proposed |
| lineItem/UsageType | SkuMeter | Requires semantic validation | Pending |
| lineItem/Operation | ChargeDescription | Preserve operation description | Proposed |
| lineItem/UnblendedRate | No confirmed target | Retain as source metadata until validated | Pending |

## 4. Required FOCUS Fields Not Available in Source

The following fields need additional data or an approved derivation:

- BillingAccountId
- BillingAccountName
- BillingCurrency
- SubAccountName
- ConsumedUnit
- ChargePeriodStart
- ChargePeriodEnd
- ListCost
- ContractedCost

Do not populate missing fields with invented values.

## 5. Transformation Rules

1. Convert billing period dates into the required FOCUS timestamp format.
2. Preserve account IDs and resource IDs without changing their values.
3. Map AWS service codes to readable service names using a controlled mapping.
4. Map AWS line item types to valid FOCUS ChargeCategory values.
5. Preserve usage quantities, but do not invent missing units.
6. Use UnblendedCost for BilledCost only as a documented approximation for this synthetic dataset.
7. EffectiveCost may equal BilledCost for the current usage-only mock dataset, subject to the team's approved assumptions.
8. Retain source fields that do not have a confirmed FOCUS equivalent.

## 6. Data Quality Considerations

- Validate required FOCUS columns.
- Check for null values in mandatory fields.
- Validate numeric cost and quantity fields.
- Check timestamp formats.
- Verify account and service mappings.
- Confirm that source and normalized record counts match.
- Compare total AWS source cost with normalized cost.


## 7. Important Assumptions

- The current dataset contains synthetic usage-only records.
- It does not represent a complete production AWS CUR export.
- No unsupported billing hierarchy, currency, unit, or pricing information will be fabricated.
- Final mappings must be reviewed against the official FOCUS specification and the team's common schema.

## 8. References

- FOCUS 1.5 Specification: https://focus.finops.org/docs/specification/v1-5/
- FOCUS Column Library: https://focus.finops.org/docs/column-library/
