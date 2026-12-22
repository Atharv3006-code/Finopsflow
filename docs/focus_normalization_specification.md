\# FinOpsFlow — FOCUS Normalization Specification



\*\*Team:\*\* 58  

\*\*Week:\*\* 2  

\*\*Owner:\*\* Atharv  

\*\*Date:\*\* 22 December 2026



\## 1. Objective



The objective of FOCUS normalization is to standardize billing data from different cloud providers into a common structure using the FinOps Open Cost and Usage Specification (FOCUS).



This will allow AWS and Microsoft Azure billing information to be analysed consistently.



\## 2. Existing Dataset Information



\### AWS Billing Dataset



\- File: `data/aws/aws\_cur\_mock.csv`

\- Total records: 10,000

\- Total columns: 13

\- Cost column: `lineItem/UnblendedCost`

\- Account field: `lineItem/UsageAccountId`

\- Service field: `product/servicecode`

\- Resource field: `lineItem/ResourceId`

\- Usage field: `lineItem/UsageAmount`

\- Line item type: All 10,000 records contain `Usage`.

\- Total UnblendedCost: 196213.393988



\### Azure Billing Dataset



\- File: `data/raw/azure\_billing\_1m.csv`

\- Total records: 1,000,000

\- Total columns: 12

\- Cost column: `BilledCost`

\- Billing account: `BillingAccountId`

\- Sub-account: `SubAccountId`

\- Service field: `ServiceName`

\- Resource field: `ResourceId`

\- Usage field: `UsageQuantity`

\- Currency: USD

\- Provider: Microsoft



\## 3. Preliminary Common Field Mapping



| Common field | AWS source | Azure source |

|---|---|---|

| BillingAccountId | lineItem/UsageAccountId (provisional) | BillingAccountId |

| SubAccountId | lineItem/UsageAccountId (provisional) | SubAccountId |

| ServiceName | product/servicecode | ServiceName |

| ResourceId | lineItem/ResourceId | ResourceId |

| RegionName | product/region | Region |

| ConsumedQuantity | lineItem/UsageAmount | UsageQuantity |

| BillingPeriodStart | bill/BillingPeriodStartDate | Requires verification |

| BillingPeriodEnd | bill/BillingPeriodEndDate | Requires verification |

| ChargePeriodStart | Requires verification | ChargePeriodStart |

| ChargePeriodEnd | Requires verification | ChargePeriodEnd |

| BilledCost | Requires FOCUS semantic validation | BilledCost |

| EffectiveCost | Requires cost semantic validation | Requires cost semantic validation |



\## 4. Initial Data Quality Findings



\### AWS

\- All 10,000 records have LineItemType = Usage.

\- UnblendedCost has a minimum value of 0.000025.

\- UnblendedCost has a maximum value of 124.352930.

\- AWS currency is not available as an explicit column in the current dataset.



\### Azure

\- All 1,000,000 records have ProviderName = Microsoft.

\- All 1,000,000 records have BillingCurrency = USD.

\- BilledCost and UsageQuantity are available for cost and usage analysis.



\## 5. Normalization Considerations



1\. Both providers must follow a consistent common schema.

2\. Account hierarchy must be mapped correctly.

3\. Currency information must be verified before combining costs.

4\. BilledCost and EffectiveCost must not be treated as interchangeable without validating their definitions.

5\. AWS UnblendedCost must not automatically be considered EffectiveCost.

6\. Missing or unavailable fields must be handled explicitly rather than populated with unsupported assumptions.

7\. Date fields must be mapped according to their actual billing and charge-period meanings.



\## 6. Pending Validation



\- Verify AWS currency configuration.

\- Confirm AWS account hierarchy.

\- Verify Azure billing-period field availability.

\- Establish valid BilledCost and EffectiveCost mappings.

\- Validate common schema compatibility between both providers.



\## 7. Day 1 Status



Initial AWS and Azure dataset inspection, column identification, sample analysis, and preliminary mapping have been completed.



Further implementation and validation will be performed during Week 2.

