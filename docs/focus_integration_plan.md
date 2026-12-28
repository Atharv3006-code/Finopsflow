# FinOpsFlow — FOCUS Data Integration Plan



**Team:** 58  

**Week:** 2  

**Owner:** Atharv  

**Date:** 23 December 2026



## 1. Objective



The objective of this integration plan is to define how AWS and Microsoft Azure billing data will be transformed into a common FOCUS-compatible schema.



The plan establishes a consistent integration workflow, validation rules and responsibilities for combining normalized cloud billing records.



## 2. Current Data Sources



| Provider | Source file | Records | Columns |

|---|---|---:|---:|

| AWS | data/aws/aws\_cur\_mock.csv | 10,000 | 13 |

| Azure | data/raw/azure\_billing\_1m.csv | 1,000,000 | 12 |



Both datasets will remain unchanged as original source datasets.



## 3. Proposed Integration Architecture



The integration process will follow these stages:



1\. Read the original AWS and Azure billing datasets.

2\. Inspect and validate provider-specific source columns.

3\. Apply provider-specific field mappings.

4\. Normalize data types and date formats.

5\. Handle unavailable fields without inventing values.

6\. Validate normalized records against common schema requirements.

7\. Combine compatible normalized records.

8\. Generate validation reports and integration metrics.



## 4. Common Schema Design



The proposed common schema will contain the following fields:



| Common field | Purpose |

|---|---|

| ProviderName | Identifies the cloud provider |

| BillingAccountId | Identifies the billing account |

| SubAccountId | Identifies the usage sub-account |

| ServiceName | Identifies the cloud service |

| ResourceId | Identifies the billed resource |

| RegionName | Identifies the resource region |

| ConsumedQuantity | Records the consumed quantity |

| ConsumedUnit | Records the measurement unit |

| BillingPeriodStart | Start of billing period |

| BillingPeriodEnd | End of billing period |

| ChargePeriodStart | Start of charge period |

| ChargePeriodEnd | End of charge period |

| BillingCurrency | Currency used for billing |

| BilledCost | Reported billed cost |

| EffectiveCost | Effective cost under validated or explicitly documented assumptions |
| SourceCost | Preserves the original provider cost measure for traceability |
| SourceCostType | Identifies the original source cost field |



The implemented project schema contains 17 columns: the common billing fields above plus SourceCost and SourceCostType for source-cost traceability. It is a FOCUS-aligned project subset, not a claim of full FOCUS specification compliance. Final column names, definitions, data types and required-field rules must be checked against the applicable FOCUS specification.



## 5. Provider-Specific Integration



### AWS Integration



- Read AWS CUR source records.

- Map `lineItem/UsageAccountId` to a provisional account field only after confirming its semantic role.

- Map `product/servicecode` to the candidate service field.

- Map `lineItem/ResourceId` to ResourceId.

- Map `product/region` to RegionName.

- Map `lineItem/UsageAmount` to ConsumedQuantity.

- Preserve `lineItem/UnblendedCost` as the original provider cost measure.

- Verify currency and billing-versus-charge period semantics before final mapping.



### Azure Integration



- Read Azure billing source records.

- Map `BillingAccountId` and `SubAccountId` to their corresponding common account fields.

- Map `ServiceName` to ServiceName.

- Map `ResourceId` to ResourceId.

- Map `Region` to RegionName.

- Map `UsageQuantity` to ConsumedQuantity.

- Map `UsageUnit` to UsageUnit.

- Map `ChargePeriodStart` and `ChargePeriodEnd` to corresponding charge-period fields.

- Preserve `BilledCost` and `BillingCurrency` as source values.



## 6. Cost Normalization Strategy



Cost fields require special attention.



1\. Preserve AWS UnblendedCost as its original source measure.

2\. Preserve Azure BilledCost as its original source measure.

3\. Do not assume UnblendedCost and BilledCost have identical financial semantics.

4\. For the current synthetic usage-only datasets only, map AWS UnblendedCost and Azure BilledCost to EffectiveCost under explicit provisional assumptions; do not treat these mappings as production provider-export equivalence.

5\. Do not aggregate costs across different currencies without an approved currency conversion process.

6\. Record the source cost field and provider for traceability.



EffectiveCost is implemented for the current synthetic datasets under the provisional assumptions above. The mapping must be revisited if commitment amortization, discounts, credits, taxes or other adjustments are added.



## 7. Data Validation Strategy



The following checks will be applied to normalized provider outputs:



- Required common fields must be present.

- Date columns must use consistent datetime types.

- Cost and quantity fields must use appropriate numeric types.

- Currency values must be validated.

- Missing values must be handled according to field requirements.

- Duplicate records must be checked.

- Negative costs must be reviewed rather than automatically discarded.

- Source record counts must be reconciled against normalized output counts.

- Provider-specific totals must be compared before and after transformation.

- Unavailable fields must remain explicitly unresolved or null.



## 8. Integration Responsibilities



| Member | Responsibility |

|---|---|

| Atharv | Common schema, mapping review, integration coordination and final validation |

| Priyanka | AWS billing normalization and AWS validation |

| Vishnu | Azure billing normalization and Azure validation |

| Vijayasri | dbt setup, staging models and aggregation models |



Each provider's normalized output must follow the agreed common schema before integration.



## 9. Implementation Sequence



| Date | Planned activity |

|---|---|

| 23 December | Mapping review and integration plan |

| 24 December | Integration scripts and schema checks |

| 25 December | Unified data integration and validation |

| 26 December | Benchmark coordination and mid-review report preparation |

| 27–30 December | Mid-project review |



## 10. Mid-Review Readiness Criteria



The following outcomes will be targeted before the mid-project review:



1\. AWS EC2 and Azure VM data mapped to the same common FOCUS-compatible schema.

2\. Provider-specific normalization outputs validated.

3\. Unified billing data prepared for analytical queries.

4\. dbt models available for Date, Account and ServiceCategory aggregations.

5\. EffectiveCost semantics documented and validated before use.

6\. Benchmark testing prepared for the monthly EffectiveCost aggregation requirement.

7\. Integration results and validation evidence documented.



The performance target specified in the project requirements is less than one second for monthly EffectiveCost aggregation over 10 million records in ClickHouse. This remains a target to test, not a verified result.



## 11. Current Status



The AWS and Azure source datasets have been inspected. Preliminary mappings, account hierarchy, date fields and cost consistency have been reviewed.



The integration architecture and proposed validation approach are documented.



Normalization and integration scripts have been implemented. Local execution confirmed 10,000 AWS rows, 1,000,000 Azure rows, 1,010,000 unified rows, matching common schemas, provider validation, duplicate validation, and zero EffectiveCost nulls. AWS currency and several provider-specific date/account fields remain unavailable and are preserved as null rather than fabricated.



**Status: Integration plan documented; implementation pending.**

