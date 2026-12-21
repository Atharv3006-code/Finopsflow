# AWS Billing Column Analysis – Week 2

## 1. Objective
Study the existing synthetic AWS CUR dataset and identify relevant billing fields for normalization into the FinOps Open Cost and Usage Specification (FOCUS).

## 2. Dataset Overview
- Dataset: Synthetic AWS CUR
- Total records: 1,000,000
- Total columns: 13
- AWS accounts: 5
- AWS services: 5
- AWS regions: 4
- Billing period: November 2026
- Data type: Synthetic / Mock

## 3. AWS Billing Column Classification

| Category | AWS Column |
|---|---|
| Billing | bill/BillingPeriodStartDate |
| Billing | bill/BillingPeriodEndDate |
| Account | lineItem/UsageAccountId |
| Charge | lineItem/LineItemType |
| Service | lineItem/ProductCode |
| Usage | lineItem/UsageType |
| Usage | lineItem/Operation |
| Usage | lineItem/UsageAmount |
| Pricing | lineItem/UnblendedRate |
| Cost | lineItem/UnblendedCost |
| Location | product/region |
| Service | product/servicecode |
| Resource | lineItem/ResourceId |

## 4. Preliminary AWS-to-FOCUS Mapping

| AWS CUR Column | Potential FOCUS Column | Mapping Type |
|---|---|---|
| bill/BillingPeriodStartDate | BillingPeriodStart | Direct |
| bill/BillingPeriodEndDate | BillingPeriodEnd | Direct |
| lineItem/UsageAccountId | SubAccountId | Potential direct |
| lineItem/ProductCode | ServiceName | Transformation |
| lineItem/LineItemType | ChargeCategory | Transformation |
| lineItem/UsageAmount | ConsumedQuantity | Potential direct |
| lineItem/UnblendedCost | BilledCost | Conditional |
| lineItem/UnblendedCost | EffectiveCost | Conditional |
| product/region | RegionId | Direct |
| lineItem/ResourceId | ResourceId | Direct |
| lineItem/UsageType | SkuMeter | Potential transformation |
| lineItem/Operation | ChargeDescription | Potential transformation |

## 5. Identified Data Gaps

The current AWS dataset does not contain:
- Billing account name and confirmed billing account hierarchy.
- Billing currency.
- Explicit consumption units.
- Individual charge period start and end timestamps.
- Separate list cost and contracted cost.
- Discounts, credits and tax records.

These fields require further investigation before implementing normalization.

## 6. Important Observations

1. The dataset contains usage-only records.
2. Each AWS service has synthetic usage and pricing information.
3. Resource IDs are unique synthetic identifiers.
4. Billing period dates are shared across the dataset.
5. Some FOCUS fields require transformations rather than direct column renaming.
6. Missing information must not be populated with unsupported assumptions.

## 7. Conclusion

The existing 13-column AWS CUR dataset provides a foundation for AWS-to-FOCUS normalization.

The next steps are to finalize the common FOCUS mapping, identify required transformations, and implement the AWS normalization pipeline.

## 8. Reference
FOCUS official specification:
https://focus.finops.org/docs/specification/v1-5/

FOCUS column library:
https://focus.finops.org/docs/column-library/