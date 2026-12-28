# AWS CUR to FOCUS 1.0 Column Mapping

## 1. Objective

This document describes the evidence-based mapping between the synthetic AWS Cost and Usage Report (CUR) dataset and the FinOps Open Cost and Usage Specification (FOCUS) 1.0.

The objective is to map only semantically valid fields, preserve original AWS data, and document unavailable mandatory FOCUS fields without generating fabricated values.

## 2. Source Dataset

- Dataset: Synthetic AWS CUR
- Records: 10,000
- Source columns: 13
- Billing period: November 2026
- Data type: Synthetic / Mock
- Source file: `data/aws/aws_cur_mock_10000_backup.csv`

The original source dataset must remain unchanged.

## 3. Source Data Quality Findings

| Validation | Result |
|---|---:|
| Total records | 10,000 |
| Source columns | 13 |
| Columns containing NULL values | 0 |
| Exact duplicate records | 0 |
| Unique ResourceIds | 9,993 |
| Records with repeated ResourceIds | 14 |
| Line item types | Usage only |
| AWS product codes | 5 |
| ProductCode matches servicecode | Yes |

Repeated ResourceIds represent different billing records and must not be treated as duplicate records.

## 4. AWS-to-FOCUS 1.0 Mapping

| AWS CUR Source Column | FOCUS 1.0 Target | Mapping Decision |
|---|---|---|
| bill/BillingPeriodStartDate | BillingPeriodStart | Valid; preserve inclusive billing-period start |
| bill/BillingPeriodEndDate | BillingPeriodEnd | Valid; preserve exclusive billing-period end |
| lineItem/LineItemType | ChargeCategory | Map observed Usage records to Usage |
| product/region | RegionId | Valid; preserve provider region identifier |
| lineItem/ResourceId | ResourceId | Valid; preserve resource identifier; duplicates allowed |
| lineItem/UsageAmount | ConsumedQuantity | Not mapped; consumed unit is unavailable |
| lineItem/UsageAccountId | No confirmed target | Retain as AwsUsageAccountId; account hierarchy is unknown |
| lineItem/ProductCode | No confirmed target | Retain as AwsProductCode |
| product/servicecode | No confirmed target | Retain as AwsServiceCode |
| lineItem/UsageType | No confirmed target | Retain as AwsUsageType |
| lineItem/Operation | No confirmed target | Retain as AwsOperation |
| lineItem/UnblendedRate | No confirmed target | Retain as AwsUnblendedRate |
| lineItem/UnblendedCost | No confirmed target | Retain as AwsUnblendedCost; do not map to BilledCost or EffectiveCost |

## 5. Unavailable Mandatory FOCUS Fields

The source dataset does not provide sufficient evidence to populate the following mandatory FOCUS 1.0 fields:

- BilledCost
- EffectiveCost
- BillingAccountId
- BillingAccountName
- BillingCurrency
- ChargePeriodStart
- ChargePeriodEnd
- ContractedCost
- InvoiceIssuer
- Provider
- Publisher
- ServiceCategory
- ServiceName

These fields must not be populated using invented or unsupported values.

Other fields requiring additional source information include ConsumedUnit and the billing account hierarchy.

The output must be described as a partially mapped FOCUS 1.0 staging dataset, not a fully FOCUS 1.0 compliant dataset.

## 6. Transformation Rules

1. Preserve the original AWS source dataset.
2. Convert billing-period dates to appropriate timestamp values.
3. Map the observed AWS Usage line item type to FOCUS ChargeCategory Usage.
4. Preserve the AWS region identifier in RegionId.
5. Preserve ResourceId without assuming uniqueness.
6. Preserve UsageAmount as AWS source metadata until its consumed unit is confirmed.
7. Do not map UnblendedCost to BilledCost or EffectiveCost.
8. Do not generate BillingCurrency, ChargePeriod dates, billing account hierarchy, or unavailable mandatory values.
9. Retain original AWS-specific fields for traceability.
10. Do not modify the shared DuckDB database during this correction.

## 7. Validation Requirements

The corrected implementation must validate:

- Source record count and normalized record count.
- Required mapped fields and their data types.
- NULL values in mapped fields.
- Billing-period date validity.
- ChargeCategory mapping.
- RegionId and ResourceId preservation.
- Exact duplicate source records.
- Preservation of original AWS cost values.
- Unavailable mandatory FOCUS fields.

ResourceId uniqueness must not be used as a duplicate-record validation requirement.

Cost validation must not claim that AWS UnblendedCost equals FOCUS BilledCost or EffectiveCost.

## 8. Limitations

The dataset is synthetic and contains only usage-based AWS billing records.

The source does not contain sufficient information to generate a fully FOCUS 1.0 compliant Cost and Usage dataset.

Cost values, billing currency, charge periods, billing hierarchy, and service classifications must be obtained from reliable source information before completing the missing mappings.

## 9. References

- FOCUS 1.0 Specification: https://focus.finops.org/docs/specification/v1-0/
- FOCUS 1.0 Column Definitions: https://focus.finops.org/docs/specification/v1-0/columns/
- FOCUS 1.0 Changelog: https://focus.finops.org/docs/specification/v1-0/changelog/