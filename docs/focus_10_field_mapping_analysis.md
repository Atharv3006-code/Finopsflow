# FOCUS 1.0 Field Mapping Analysis — AWS and Azure

**Team:** 58  
**Owner:** Atharv  
**Date:** 28 December 2026  
**Target:** FOCUS 1.0 — Cost and Usage

## 1. Purpose and authoritative baseline

This analysis reviews the existing AWS mock CUR and Azure billing inputs against the exact FOCUS 1.0 Cost and Usage column library. It does not change source datasets, the shared DuckDB, or the project target.

The official FOCUS 1.0 column library defines **43 columns**:
- **21 Mandatory**
- **20 Conditional**
- **2 Recommended**

Official reference: [FOCUS 1.0 — Cost and Usage Column Library](https://focus.finops.org/docs/specification/v1-0/columns/).

A Mandatory column must be present and satisfy its column requirements. Conditional columns apply when the relevant feature/capability applies. Recommended columns should be included where available. The 20 Conditional columns must not be treated as 20 unconditional mandatory gaps.

## 2. Inputs and evidence currently available

| Provider | Existing source | Rows | Columns | Evidence available |
|---|---|---:|---:|---|
| AWS | `data/aws/aws_cur_mock.csv` | 10,000 | 13 | Existing mapping review, source audit output and cost validation |
| Microsoft Azure | `data/raw/azure_billing_1m.csv` | 1,000,000 | 12 | Existing mapping review, source audit output and cost validation |
| FOCUS reference | `data/billing.csv` | 100,000 | 44 | Existing reference-dataset analysis; not a source from which values may be copied |

The AWS and Azure CSVs are local project inputs and were not available through the repository's GitHub file API during this review. Therefore, this document distinguishes **known source evidence**, **candidate mappings**, and **not yet verified**. It does not claim that a field is absent merely because the first audit's limited candidate dictionary did not include it.

## 3. Important limitation in the first header audit

`src/focus_10_conformance_audit.py` checks whether a small, explicitly configured set of candidate source-header names exists. Its result is useful for an initial header check, but:

1. It does not inspect all possible semantic mappings for every FOCUS column.
2. “Mandatory columns without candidate source fields” means no candidate was configured/found by that audit; it is **not conclusive proof** that no possible source derivation exists.
3. It does not inspect full-dataset null rates, actual value distributions, data types, allowed values, or cost semantics.
4. It is not the official FOCUS Validator and cannot certify conformance.

A source-profile run is required before finalizing the complete mapping matrix. The companion script `src/focus_10_source_profile.py` profiles the existing local CSVs without modifying them.

## 4. Mandatory-column mapping review

| FOCUS 1.0 column | AWS evidence / candidate | Azure evidence / candidate | Current decision |
|---|---|---|---|
| `BilledCost` | `lineItem/UnblendedCost` exists, but is not accepted as equivalent without proof of FOCUS billed-cost semantics. | `BilledCost` source field exists; candidate direct mapping. Confirm invoice-basis meaning and values. | Azure candidate; AWS unresolved. |
| `BillingAccountId` | No verified parent billing-account field. `UsageAccountId` is not automatically the billing account. | `BillingAccountId` source field exists. | Azure candidate; AWS unresolved. |
| `BillingAccountName` | No verified source field. | No verified source field. | Unresolved for both. |
| `BillingCurrency` | No explicit currency field in the reviewed AWS schema. | `BillingCurrency` exists; reviewed data reports USD throughout. | Azure candidate; AWS unresolved. |
| `BillingPeriodEnd` | `bill/BillingPeriodEndDate` exists. | Not present in the reviewed 12-column schema. | AWS candidate; Azure unresolved. |
| `BillingPeriodStart` | `bill/BillingPeriodStartDate` exists. | Not present in the reviewed 12-column schema. | AWS candidate; Azure unresolved. |
| `ChargeCategory` | `lineItem/LineItemType` was reported as Usage for all 10,000 rows. A documented crosswalk is required; this is not a simple rename. | No verified source field. | AWS transformation candidate; Azure unresolved. |
| `ChargeClass` | No verified correction/regular classification field. | No verified correction/regular classification field. | Unresolved for both. |
| `ChargeDescription` | No verified source field established in the reviewed mapping. | No verified source field established in the reviewed mapping. | Unresolved; inspect complete headers before concluding absence. |
| `ChargePeriodEnd` | Candidate `lineItem/UsageEndDate` was not found by the first header audit. | `ChargePeriodEnd` exists. | Azure candidate; AWS unresolved. |
| `ChargePeriodStart` | Candidate `lineItem/UsageStartDate` was not found by the first header audit. | `ChargePeriodStart` exists. | Azure candidate; AWS unresolved. |
| `ContractedCost` | No verified contracted-price/contracted-cost source measure. | No verified contracted-cost source measure. | Unresolved for both. |
| `EffectiveCost` | `UnblendedCost` alone does not establish amortized cost. | `BilledCost` alone does not establish amortized cost. | Unresolved for both; do not populate by assumption. |
| `InvoiceIssuer` | No verified invoice-issuer field. | No verified invoice-issuer field. | Unresolved for both. |
| `ListCost` | No verified list unit price and pricing quantity pair. | No verified list-cost or list-price pair. | Unresolved for both. |
| `PricingQuantity` | `UsageAmount` is a ConsumedQuantity candidate, not automatically PricingQuantity. | `UsageQuantity` is a ConsumedQuantity candidate, not automatically PricingQuantity. | Unresolved; do not copy consumed quantity without pricing semantics. |
| `PricingUnit` | No verified pricing unit. | `UsageUnit` is a ConsumedUnit candidate, not automatically PricingUnit. | Unresolved for both. |
| `Provider` | Dataset provenance identifies AWS; validate the provider entity meaning before using a constant. | `ProviderName` is present and reported as Microsoft; candidate mapping. | Candidate for both; semantic review required. |
| `Publisher` | No verified publisher field. | No verified publisher field. | Unresolved for both; do not assume Publisher = Provider. |
| `ServiceCategory` | No verified FOCUS service-category taxonomy field or approved crosswalk. | No verified FOCUS service-category taxonomy field or approved crosswalk. | Requires an explicit, documented taxonomy crosswalk. |
| `ServiceName` | `product/servicecode` exists. Confirm it represents the FOCUS service name at the row grain. | `ServiceName` exists. | Candidate for both. |

## 5. Conditional and recommended columns

Conditional columns are required when their applicability conditions are met. Their absence alone does not prove non-conformance; the source capabilities and applicability criteria must first be established.

| FOCUS 1.0 column | AWS evidence / candidate | Azure evidence / candidate | Review note |
|---|---|---|---|
| `CommitmentDiscountCategory` | No verified field. | No verified field. | Check commitment-discount support and source details. |
| `CommitmentDiscountId` | No verified field. | No verified field. | Do not invent identifiers. |
| `CommitmentDiscountName` | No verified field. | No verified field. | Do not infer from service names. |
| `CommitmentDiscountStatus` | No verified field. | No verified field. | Applicability and source evidence required. |
| `CommitmentDiscountType` | No verified field. | No verified field. | Applicability and source evidence required. |
| `ConsumedQuantity` | `lineItem/UsageAmount` candidate. | `UsageQuantity` candidate. | Validate units, sign, nullability and row meaning. |
| `ConsumedUnit` | No explicit unit was established. | `UsageUnit` candidate. | AWS unit gap remains. |
| `ContractedUnitPrice` | `UnblendedRate` exists, but it is not automatically a FOCUS contracted unit price. | No verified contracted unit price. | Requires rate semantics and pricing-unit alignment. |
| `ListUnitPrice` | `UnblendedRate` is not automatically list price. | No verified list unit price. | Requires provider list-price evidence. |
| `PricingCategory` | No verified pricing-category crosswalk. | No verified pricing-category field. | Do not infer from charge category. |
| `RegionId` | `product/region` is a region-name candidate, not a region ID. | `Region` is a region-name candidate, not a region ID. | Region ID unresolved. |
| `RegionName` | `product/region` candidate. | `Region` candidate. | Validate naming and nulls. |
| `ResourceId` | `lineItem/ResourceId` candidate. | `ResourceId` candidate. | Validate resource-level grain and nulls. |
| `ResourceName` | No verified field. | No verified field. | Unresolved. |
| `ResourceType` | No verified field. | No verified field. | Requires source evidence or approved derivation. |
| `SkuId` | No verified field. | No verified field. | Unresolved. |
| `SkuPriceId` | No verified field. | No verified field. | Unresolved. |
| `SubAccountId` | `lineItem/UsageAccountId` candidate; confirm FOCUS account hierarchy role. | `SubAccountId` exists. | Candidate for both; AWS remains provisional. |
| `SubAccountName` | No verified field. | No verified field. | Unresolved. |
| `Tags` | No verified tag object/JSON field. | No verified tag object/JSON field. | Inspect complete headers and tag representation. |
| `AvailabilityZone` (Recommended) | No verified field. | No verified field. | Include only if source supports it. |
| `ChargeFrequency` (Recommended) | No verified field. | No verified field. | Include only if source supports it. |

## 6. Cost-field rules that must be preserved

FOCUS 1.0 defines different meanings for the mandatory cost metrics:

- **BilledCost** is the invoicing-basis charge, inclusive of reduced rates and discounts, excluding amortization of relevant prepaid purchases. It must not be null.
- **EffectiveCost** is the amortized charge cost after reduced rates, discounts and applicable portions of prepaid purchases. It must not be null in a conformant dataset.
- **ContractedCost** is based on contracted unit price multiplied by PricingQuantity, subject to the specification's related-charge rules.
- **ListCost** is based on list unit price multiplied by PricingQuantity, subject to the specification's related-charge rules.

Official references:
- [BilledCost — FOCUS 1.0](https://focus.finops.org/docs/specification/v1-0/columns/cost-and-usage/billed-cost/)
- [EffectiveCost — FOCUS 1.0](https://focus.finops.org/docs/specification/v1-0/columns/cost-and-usage/effective-cost/)
- [ContractedCost — FOCUS 1.0](https://focus.finops.org/docs/specification/v1-0/columns/cost-and-usage/contracted-cost/)
- [ListCost — FOCUS 1.0](https://focus.finops.org/docs/specification/v1-0/columns/cost-and-usage/list-cost/)

The AWS relationship `UsageAmount × UnblendedRate ≈ UnblendedCost` confirms internal arithmetic consistency only. It does not prove that UnblendedRate is a FOCUS ListUnitPrice or ContractedUnitPrice, nor that UnblendedCost is BilledCost or EffectiveCost.

Azure's complete BilledCost values and USD currency are useful source evidence, but they do not derive EffectiveCost, ContractedCost or ListCost.

The current normalization retains original source cost measures in `SourceCost` / `SourceCostType`. For integration testing, it also populates interim `BilledCost` and estimated `EffectiveCost` under explicit project assumptions. Those populated values are not provider-verified FOCUS semantics and do not establish conformance. This is an interim staging state, not a FOCUS-conformant final output.

## 7. Corrections to the interpretation of the first audit

The first audit's counts were:
- AWS: 3 mandatory columns with configured candidate source fields; 18 without configured candidates.
- Azure: 6 mandatory columns with configured candidate source fields; 15 without configured candidates.

These counts are a result of the audit's current mapping dictionary, not a final mapping-completeness score. For example, the reviewed source evidence also contains AWS `lineItem/LineItemType` and Azure `ProviderName`, which were not represented as candidates in the first audit dictionary. The next profiling step must inspect the complete source headers and values and then update the candidate map.

## 8. Next validation sequence

1. Run `src/focus_10_source_profile.py` against the existing local AWS and Azure CSVs.
2. Review every source header, full-dataset null count, data type, numeric range, date range and relevant low-cardinality values.
3. Finalize only evidence-backed source-to-FOCUS mappings, including any explicit crosswalks.
4. Record mandatory fields that cannot be derived from the current synthetic source data as genuine data-generation gaps.
5. Assess applicability for the 20 Conditional columns before deciding which are required.
6. Build a complete 43-column FOCUS 1.0 output only after valid values/derivations exist for all applicable requirements.
7. Validate data types, nullability, formats, allowed values, cross-column rules, cost equations and row-level provenance.
8. Identify a validator implementation/version that explicitly supports FOCUS 1.0 before using it; do not select a later FOCUS version just because a hosted validator currently offers it.

## 9. Current conclusion

**FOCUS 1.0 remains the only project target. Full conformance is not established.** Azure has stronger direct source candidates for account, currency, charge-period and billed-cost fields. AWS has candidates for billing period, service, resource, region, consumed quantity and subaccount, but important account, currency, charge-period and cost semantics remain unresolved.

No original dataset or shared DuckDB has been modified by this analysis. No missing values have been fabricated. The current 18-column unified file remains interim analytics staging only.


## 10. Superseding update — full-dataset mandatory-field audit, 30 December 2026

This section updates the preliminary candidate counts and validation sequence in Sections 7–9. The complete 21-field mandatory register was audited against the full local AWS and Azure source datasets using `src/focus_10_mapping_validation.py`.

| Provider | Rows audited | DIRECT_CANDIDATE | VERIFIED_TRANSFORMATION | TRANSFORMATION_CANDIDATE | PROJECT_ASSUMPTION | NOT_AVAILABLE |
|---|---:|---:|---:|---:|---:|---:|
| AWS | 10,000 | 3 | 1 | 1 | 4 | 12 |
| Microsoft Azure | 1,000,000 | 7 | 0 | 0 | 1 | 13 |

### Verified mapping

AWS `lineItem/LineItemType` was checked across all 10,000 records. Every value was non-null and equal to `Usage`; the explicit crosswalk maps it to the allowed FOCUS 1.0 `ChargeCategory=Usage`. The result is `VERIFIED_TRANSFORMATION`. This is a field-level result only and does not establish dataset conformance.

### Remaining mandatory gaps

- **AWS (12):** BillingAccountId, BillingAccountName, ChargeClass, ChargePeriodEnd, ChargePeriodStart, ContractedCost, InvoiceIssuer, ListCost, PricingQuantity, PricingUnit, Publisher and ServiceCategory.
- **Microsoft Azure (13):** BillingAccountName, BillingPeriodEnd, BillingPeriodStart, ChargeCategory, ChargeClass, ChargeDescription, ContractedCost, InvoiceIssuer, ListCost, PricingQuantity, PricingUnit, Publisher and ServiceCategory.

Candidate mappings remain subject to semantic validation. The audit's `PROJECT_ASSUMPTION` status is not provider evidence. The normalization pipeline currently creates explicitly documented synthetic estimates for selected cost/currency fields for analytics integration testing; these estimates must not be represented as provider-reported FOCUS values. The original source cost measures remain traceable through `SourceCost` and `SourceCostType`.

### Updated conclusion and next action

The source audit and narrow AWS ChargeCategory crosswalk validation are complete. The remaining gaps cannot be closed from the current source fields without additional evidence or source data. The next legitimate project step is to preserve the gap register, assess applicable Conditional columns separately, and obtain suitable source fields before attempting a complete 43-column FOCUS output. Do not manufacture mandatory values to force a conformance result.

**FOCUS 1.0 conformance: NOT ESTABLISHED.** This audit is not the official FOCUS Validator.
