# FinOpsFlow — FOCUS Mapping Review



**Team:** 58  

**Week:** 2  

**Owner:** Atharv  

**Date:** 23 December 2026



## 1. Objective



The objective of this review is to verify the preliminary AWS and Azure field mappings against the available billing datasets and identify mapping gaps before unified FOCUS normalization.



## 2. Dataset Structure Verification



### AWS Billing Dataset



- File: `data/aws/aws\_cur\_mock.csv`

- Total records: 10,000

- Total columns: 13

- All 13 columns have zero missing values in the inspected 1,000-row sample.

- UsageAccountId: int64

- UsageAmount: float64

- UnblendedRate: float64

- UnblendedCost: float64

- Billing period columns are stored as strings.



### Azure Billing Dataset



- File: `data/raw/azure\_billing\_1m.csv`

- Total records: 1,000,000

- Total columns: 12

- All 12 columns have zero missing values in the inspected 1,000-row sample.

- UsageQuantity: float64

- BilledCost: float64

- BillingCurrency: string

- ChargePeriodStart and ChargePeriodEnd are stored as strings.



## 3. Account Hierarchy Review



| Metric | AWS | Azure |

|---|---:|---:|

| Unique account IDs | 5 | 5 |

| Unique subaccounts | Not separately available | 40 |

| Unique account-subaccount pairs | Not established | 40 |



### Findings



- AWS provides `lineItem/UsageAccountId`.

- Azure provides separate `BillingAccountId` and `SubAccountId` fields.

- AWS UsageAccountId is a candidate for the common SubAccountId field, subject to confirmation of its FOCUS semantic role.

- AWS BillingAccountId cannot be derived reliably from the available field alone.



## 4. Date Field Review



### AWS



- Billing period start: `bill/BillingPeriodStartDate`

- Billing period end: `bill/BillingPeriodEndDate`

- Sample billing period: 1 November 2026 to 1 December 2026.



### Azure



- Charge period start: `ChargePeriodStart`

- Charge period end: `ChargePeriodEnd`

- Sample records contain different daily charge-period intervals.

- Separate billing-period start and end columns were not found in the inspected dataset schema.



### Findings



Billing periods and charge periods must remain separate concepts. Date strings should be parsed and validated before normalization.



The sample date ranges also differ between providers and must be checked for compatible reporting periods before combined analysis.



## 5. Cost Validation



### AWS Cost Validation



The following relationship was tested:



`UnblendedCost = UsageAmount × UnblendedRate`



| Metric | Result |

|---|---:|

| Total records | 10,000 |

| Matching rows | 10,000 |

| Mismatched rows | 0 |

| Total UnblendedCost | 196213.393988 |

| Calculated total | 196213.3939687304 |

| Comparison tolerance | 0.000001 |



All 10,000 rows matched within the selected tolerance.



The small aggregate difference is consistent with floating-point precision.



This confirms internal cost calculation consistency, but does not establish that AWS UnblendedCost is equivalent to FOCUS EffectiveCost.



### Azure Cost Validation



| Metric | Result |

|---|---:|

| Total records | 1,000,000 |

| Total BilledCost | 4,463,133.0793 |

| Currency | USD |

| Negative BilledCost rows | 0 |

| Missing BilledCost | 0 |

| Missing UsageQuantity | 0 |



All one million records use USD.



The Azure dataset does not contain an explicit unit-rate or EffectiveCost column.



## 6. Reviewed Common Field Mapping



| Common field | AWS source | Azure source | Review status |

|---|---|---|---|

| BillingAccountId | Not confirmed | BillingAccountId | AWS pending |

| SubAccountId | UsageAccountId | SubAccountId | AWS provisional |

| ServiceName | product/servicecode | ServiceName | Candidate |

| ResourceId | lineItem/ResourceId | ResourceId | Candidate |

| RegionName | product/region | Region | Candidate |

| ConsumedQuantity | lineItem/UsageAmount | UsageQuantity | Candidate |

| BillingPeriodStart | bill/BillingPeriodStartDate | Not available | AWS candidate |

| BillingPeriodEnd | bill/BillingPeriodEndDate | Not available | AWS candidate |

| ChargePeriodStart | Requires verification | ChargePeriodStart | AWS pending |

| ChargePeriodEnd | Requires verification | ChargePeriodEnd | AWS pending |

| BilledCost | UnblendedCost | BilledCost | FOCUS semantic validation required |

| EffectiveCost | Not established | Not available | Pending |



These are preliminary source-field candidates, not final FOCUS-compliant mappings.



## 7. Identified Mapping Gaps



1\. AWS billing currency is not explicitly available in the current dataset.

2\. AWS account hierarchy requires further verification.

3\. Azure billing-period start and end fields are not available in the inspected schema.

4\. AWS charge-period fields require verification.

5\. EffectiveCost cannot currently be derived reliably from either dataset.

6\. BilledCost and EffectiveCost must not be treated as interchangeable.

7\. Date ranges differ between the available AWS and Azure samples.

8\. Full-dataset missing-value validation is still required for AWS and Azure.



## 8. Integration Recommendations



1\. Establish one common FOCUS target schema for both providers.

2\. Preserve provider-specific source fields during normalization.

3\. Map only verified fields into common columns.

4\. Represent unavailable values as null rather than inventing values.

5\. Keep billing-period and charge-period timestamps separate.

6\. Validate currency compatibility before aggregating costs.

7\. Apply the same data types and validation rules to both provider outputs.

8\. Validate cost semantics before populating EffectiveCost.



## 9. Conclusion



The AWS and Azure datasets have been inspected and their preliminary field mappings reviewed.



AWS cost calculation consistency was verified across all 10,000 records. Azure cost, currency and basic data completeness checks were also performed.



Several mapping decisions remain provisional, particularly account hierarchy, currency and EffectiveCost.



The findings from this review will guide the integration scripts and common schema validation planned for 24 December 2026.



**Status: Mapping review completed; unresolved semantic mappings remain pending validation.**

## 10. EffectiveCost Reference Dataset Analysis

The existing FOCUS reference dataset (`data/billing.csv`) was analyzed to understand the relationship between BilledCost and EffectiveCost.

### Provider-wise Validation

| Metric | AWS | Microsoft |
|---|---:|---:|
| Total records | 94,351 | 4,964 |
| EffectiveCost null | 0 | 0 |
| EffectiveCost zero | 93,443 | 141 |
| BilledCost and EffectiveCost equal | 50,807 | 4,951 |
| EffectiveCost higher | 676 | 13 |
| BilledCost higher | 42,827 | 0 |

### Pricing and Commitment Findings

- AWS records include Standard pricing and Savings Plan commitment categories.
- Microsoft records include Standard pricing, Savings Plan and Reservation commitment categories.
- Commitment-related fields are populated in some records with non-zero EffectiveCost.

### Conclusion

The reference dataset demonstrates that BilledCost and EffectiveCost are not universally interchangeable. Their relationship varies across providers and billing records.

The synthetic datasets do not include separate commitment-amortization or discount-allocation fields. For these synthetic usage-only workloads, the project now uses documented provisional assumptions: AWS UnblendedCost is mapped to EffectiveCost, and Azure BilledCost is mapped to EffectiveCost. These assumptions do not establish production provider-export EffectiveCost equivalence and must be revisited if discounts, credits, reservations, Savings Plans, taxes or other adjustments are introduced.

The original FOCUS dataset is used as a reference for semantic validation, not as a source for copying EffectiveCost values into synthetic records.

**Status: Reference analysis completed; provisional synthetic EffectiveCost assumptions documented and implemented.**

## 11. AWS and Azure Source Cost Validation

### AWS Source Validation

- Total records: 10,000
- All records have LineItemType = Usage.
- UnblendedRate is non-zero for all 10,000 records.
- No missing UnblendedRate or UnblendedCost values.
- UsageAmount × UnblendedRate matches UnblendedCost for all 10,000 records within a tolerance of 0.000001.
- Total UnblendedCost: 196,213.39.

### Azure Source Validation

- Total records: 1,000,000.
- No missing, zero or negative BilledCost values.
- All records use USD.
- Total BilledCost: 4,463,133.08.
- BilledCost is the only field found matching price, cost, commitment or reservation-related search terms.

### EffectiveCost Reference Analysis

The 100,000-record reference dataset contains:

- EffectiveCost null records: 0.
- Zero records: 94,221.
- Positive records: 4,165.
- Negative records: 1,614.
- Positive EffectiveCost total: 2,355.22.
- Negative EffectiveCost total: -1,440.62.
- Net EffectiveCost total: 914.60.

Negative values are retained because they can represent billing adjustments or credits.

### Conclusion

AWS source costs are internally consistent, but UnblendedCost cannot automatically be treated as EffectiveCost.

Azure provides complete BilledCost values, but does not contain additional pricing, commitment or amortization fields required to establish EffectiveCost.

For the current synthetic usage-only datasets, AWS UnblendedCost and Azure BilledCost are mapped to EffectiveCost under the documented assumptions above. This is a provisional project mapping, not proof of production FOCUS EffectiveCost equivalence. Missing values in other fields must not be replaced with zero or unsupported estimates.

**Status: AWS and Azure source cost validation completed; provisional EffectiveCost mappings implemented and verified in normalized and unified outputs.**


## 12. Superseding correction — 28 December 2026

**This section supersedes the provisional EffectiveCost assumptions recorded in Sections 10 and 11.**

The earlier statements that AWS `UnblendedCost` and Azure `BilledCost` were mapped to `EffectiveCost` under synthetic pay-as-you-go assumptions are withdrawn. Those assumptions are not accepted as evidence of FOCUS 1.0 EffectiveCost semantics.

Current implementation decision:
- AWS `EffectiveCost` remains unresolved (`pd.NA`) until the source evidence supports the FOCUS 1.0 amortized-cost definition.
- Azure `EffectiveCost` remains unresolved (`pd.NA`) until the source evidence supports the FOCUS 1.0 amortized-cost definition.
- Preserve AWS `UnblendedCost` and Azure `BilledCost` in their source-cost fields; do not relabel them as EffectiveCost.
- Do not use the reference dataset to copy or manufacture EffectiveCost values.

The current detailed review is maintained in `docs/focus_10_field_mapping_analysis.md`. The read-only full-dataset profiling utility is `src/focus_10_source_profile.py`.

**Current status:** FOCUS 1.0 remains the target. Full FOCUS conformance is not established. The current 18-column normalized output remains interim analytics staging only; it is not a complete FOCUS 1.0 dataset.


## 13. Final Week 2 correction and audit status — 30 December 2026

This section supersedes the earlier EffectiveCost implementation wording in Sections 10–12. The current normalization implementation uses explicit synthetic project assumptions for integration testing:

- AWS: the source contains Usage rows only. `UnblendedCost` is retained as `SourceCost` and used as interim `BilledCost` and estimated `EffectiveCost`; USD is a project-level currency assumption because the AWS source has no currency column.
- Microsoft Azure: source `BilledCost` is retained as `SourceCost` and used as interim estimated `EffectiveCost` under a documented no-separate-discount/amortization assumption.
- These values are synthetic estimates, not provider-reported FOCUS values and not proof of FOCUS semantic equivalence. The assumptions are recorded by `src/focus_normalization.py` in `data/processed/focus_normalization_assumptions.json` when run locally.

The final 21-field mandatory audit on 30 December 2026 reported:

| Provider | Rows | Direct candidate | Verified transformation | Transformation candidate | Project assumption | Not available |
|---|---:|---:|---:|---:|---:|---:|
| AWS | 10,000 | 3 | 1 | 1 | 4 | 12 |
| Microsoft Azure | 1,000,000 | 7 | 0 | 0 | 1 | 13 |

AWS `lineItem/LineItemType` was checked across all 10,000 rows. All observed non-null values were `Usage` and mapped through the explicit crosswalk to FOCUS `ChargeCategory=Usage`. This verifies only that narrow field mapping.

The detailed gap assessment is maintained in `docs/focus_10_conformance_gap_assessment.md`, and the complete field-by-field analysis is maintained in `docs/focus_10_field_mapping_analysis.md`.

**Week 2 mapping evidence status:** source profiling, normalization assumptions, unified-data checks and the mandatory-field evidence audit have been documented. Some mandatory fields remain unavailable from the current sources; candidate fields still require semantic validation. **FOCUS 1.0 conformance remains NOT ESTABLISHED.**
