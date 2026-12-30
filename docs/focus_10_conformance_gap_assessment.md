# FOCUS 1.0 Conformance Gap Assessment

**Team:** 58  
**Owner:** Atharv  
**Date:** 28 December 2026  
**Target dataset:** FOCUS 1.0 Cost and Usage

## 1. Specification baseline

The project requirement is FOCUS 1.0. Its official Cost and Usage column library defines 43 columns with mandatory, conditional, and recommended feature levels.

Official reference: https://focus.finops.org/docs/specification/v1-0/columns/

## 2. Existing inputs

- AWS mock CUR: `data/aws/aws_cur_mock.csv` — 10,000 records, 13 columns.
- Azure mock billing: `data/raw/azure_billing_1m.csv` — 1,000,000 records, 12 columns.
- FOCUS reference data: `data/billing.csv` — 100,000 records, 44 columns.

No alternative dataset is being introduced. The original files and shared DuckDB remain unchanged.

## 3. Gap assessment approach

The new `src/focus_10_conformance_audit.py` checks whether candidate source fields exist for the FOCUS 1.0 Cost and Usage columns. A header match is not proof that the source value has the required FOCUS meaning.

The audit does not synthesize data and does not replace the official FOCUS Validator.

## 4. Cost semantics and interim normalization

The Week 2 normalization pipeline now produces a 18-column common analytics staging structure. To make the synthetic sample usable for integration testing, it applies explicitly declared assumptions:

- AWS: the current mock input contains Usage line items only. For this sample, `UnblendedCost` is retained as `SourceCost` and used as interim `BilledCost` and estimated `EffectiveCost`. `USD` is an explicit project-level synthetic assumption because the source has no currency field.
- Azure: source `BilledCost` is retained as `SourceCost` and used as interim estimated `EffectiveCost`, under a no-separate-discount/amortization assumption.
- These estimates are not provider-reported FOCUS values and are not accepted as proof of semantic equivalence.
- The exact assumptions and warnings are written to `data/processed/focus_normalization_assumptions.json` when the normalization script runs.
- Billing-period and charge-period timestamps must not be substituted. Missing billing account, invoice issuer, pricing, or other required information must not be guessed.

The unified dataset's populated cost fields therefore support pipeline/integration testing only. They do not close the official FOCUS conformance gaps.

## 5. Completion criteria

1. Map the exact FOCUS 1.0 column IDs.
2. Verify source semantics and values for each mapped field.
3. Resolve mandatory fields and applicable conditional requirements using traceable source evidence.
4. Validate data types, nullability, formats, allowed values, cost calculations, and dataset-level rules.
5. Run the official FOCUS Validator and retain its output.
6. Report conformance only after successful applicable validation.

## 6. Current status

**FOCUS 1.0 is the project target. Source-header audit is prepared. Full conformance is not yet established.**

The current 18-column output remains an interim analytics staging structure only; it is not a complete 43-column FOCUS 1.0 dataset.

## 7. Mandatory-field evidence audit — 30 December 2026

The mapping register in `src/focus_10_mapping_validation.py` was updated to assess all 21 FOCUS 1.0 mandatory fields separately for the current AWS and Microsoft source files. It checks configured source-field candidates against the actual CSV headers and writes:

- `data/processed/focus_10_mapping_validation.json` — detailed provider/field evidence and reasons.
- `data/processed/focus_10_mandatory_field_matrix.csv` — reviewable provider-by-field matrix.

The audit uses four conservative statuses:

- **DIRECT_CANDIDATE:** a source field exists, but semantic equivalence still needs verification.
- **TRANSFORMATION_CANDIDATE:** a source field exists, but an explicit crosswalk and allowed-value validation are needed.
- **PROJECT_ASSUMPTION:** an interim synthetic value is used for pipeline testing; it is not provider evidence.
- **NOT_AVAILABLE:** no supported mapping is established from the current source.

The audit deliberately does not equate AWS `UsageAmount` with FOCUS `PricingQuantity`, Azure `UsageUnit` with FOCUS `PricingUnit`, or charge-period timestamps with billing-period boundaries. It also keeps AWS synthetic USD and both providers' interim EffectiveCost estimates visibly classified as project assumptions.

**This is a gap/evidence register, not a validator.** Candidate fields must still be reviewed against FOCUS definitions, conditional requirements, allowed values and dataset-level rules. The current 18-column unified output remains an interim analytics staging structure; FOCUS 1.0 conformance is **NOT ESTABLISHED**.

### 7.1 Verified narrow transformation — AWS ChargeCategory

The AWS source profile showed the mock dataset contains only `lineItem/LineItemType = Usage`. The mapping audit now checks every row's source value against an explicit crosswalk:

| AWS source value | FOCUS 1.0 ChargeCategory |
|---|---|
| Usage | Usage |

FOCUS 1.0 requires ChargeCategory to be non-null and one of: Usage, Purchase, Tax, Credit, or Adjustment. The current AWS mapping is accepted only when every observed source value is non-null and covered by the crosswalk. The script reports this separately as `VERIFIED_TRANSFORMATION`; it does not claim that the other mandatory fields or the dataset conform.

Official FOCUS 1.0 references:
- Charge Category: https://focus.finops.org/docs/specification/v1-0/columns/cost-and-usage/charge-category/
- Pricing Quantity: https://focus.finops.org/docs/specification/v1-0/columns/cost-and-usage/pricing-quantity/
- Contracted Cost: https://focus.finops.org/docs/specification/v1-0/columns/cost-and-usage/contracted-cost/

PricingQuantity is distinct from ConsumedQuantity and must be based on the pricing unit. Therefore neither AWS UsageAmount nor Azure UsageQuantity is automatically copied into PricingQuantity. ContractedCost is a mandatory non-null cost metric; it cannot be populated merely by relabeling BilledCost without evidence of the required contracted-price semantics.


### 7.2 Full-dataset mandatory-field audit result — 30 December 2026

The updated audit was run against the complete local source datasets. It checked all 21 FOCUS 1.0 Mandatory fields for each provider. The AWS ChargeCategory crosswalk was evaluated across all 10,000 rows, not just a sample.

| Provider | Source rows | Direct candidate | Verified transformation | Transformation candidate | Project assumption | Not available |
|---|---:|---:|---:|---:|---:|---:|
| AWS | 10,000 | 3 | 1 | 1 | 4 | 12 |
| Microsoft Azure | 1,000,000 | 7 | 0 | 0 | 1 | 13 |

**Verified AWS transformation:** all 10,000 observed `lineItem/LineItemType` values were non-null and equal to `Usage`. The explicit crosswalk maps `Usage → Usage`, which is an allowed FOCUS 1.0 ChargeCategory value. No unmapped values were observed. This verifies only this ChargeCategory mapping for the audited source rows.

**AWS gaps:** BillingAccountId, BillingAccountName, ChargeClass, ChargePeriodEnd, ChargePeriodStart, ContractedCost, InvoiceIssuer, ListCost, PricingQuantity, PricingUnit, Publisher and ServiceCategory remain unavailable from established source evidence.

**Microsoft Azure gaps:** BillingAccountName, BillingPeriodEnd, BillingPeriodStart, ChargeCategory, ChargeClass, ChargeDescription, ContractedCost, InvoiceIssuer, ListCost, PricingQuantity, PricingUnit, Publisher and ServiceCategory remain unavailable from established source evidence.

The seven Azure direct candidates and three AWS direct candidates are still candidates, not semantic proof. Project assumptions are not provider-supplied evidence. In particular, the synthetic currency and EffectiveCost estimates in the normalization pipeline do not establish FOCUS conformance.

The machine-readable results are written locally by the audit to:
- `data/processed/focus_10_mapping_validation.json`
- `data/processed/focus_10_mandatory_field_matrix.csv`

**Audit conclusion: the mandatory-field evidence audit completed successfully; FOCUS 1.0 conformance remains NOT ESTABLISHED.** The remaining gaps require better source data or independently validated derivations. Do not fill them with guessed values.


### 7.3 Implementation update — verified ChargeCategory carried into staging

The verified AWS mapping is now applied by `src/focus_normalization.py` instead of existing only in the audit report:

- Added `ChargeCategory` to the shared normalized staging schema.
- AWS maps `lineItem/LineItemType` through the explicit `Usage → Usage` crosswalk and fails normalization if any row is null or unmapped.
- Azure `ChargeCategory` remains null because its current source does not provide explicit category evidence or a validated crosswalk.
- `src/unify_billing_data.py` now checks observed categories against the FOCUS 1.0 allowed set, requires every AWS row in this Usage-only sample to have `ChargeCategory=Usage`, and reports Azure nulls rather than fabricating categories.

This is a real field-level implementation improvement in the 18-column interim analytics staging schema. It does not turn the staging dataset into a complete 43-column FOCUS 1.0 dataset and does not change the overall conformance result: **NOT ESTABLISHED**.


## 8. Conditional and Recommended column evidence inventory — 30 December 2026

Added `src/focus_10_conditional_applicability_audit.py` to inventory the 20 Conditional and 2 Recommended FOCUS 1.0 columns against the configured source-header candidates for AWS and Microsoft Azure.

The audit writes:
- `data/processed/focus_10_conditional_applicability_audit.json`
- `data/processed/focus_10_conditional_applicability_matrix.csv`

The audit intentionally separates three concepts:
1. **Header evidence:** whether a configured candidate source field exists.
2. **Applicability:** whether the feature/condition that triggers a Conditional column applies to the source records.
3. **Semantic validation:** whether the source value satisfies the FOCUS column definition.

Only the first concept is checked by this script. Applicability is recorded as `UNDETERMINED_REQUIRES_FEATURE_EVIDENCE`; semantic validation is `NOT_PERFORMED`. A missing header is not used to claim that a feature is not applicable, and a header match is not treated as a valid mapping. Commitment, pricing, SKU, resource, tag and other feature-specific requirements need provider/source evidence before they can be classified.

The 20 Conditional columns are assessed separately from the 21 Mandatory columns. The two Recommended columns are inventoried separately and are not counted as mandatory gaps.

## 9. Week 2 implementation and evidence status

Completed implementation/documentation items:
- AWS and Azure normalization into a shared 18-column interim analytics schema.
- Explicit, machine-readable project assumptions for synthetic AWS currency and interim cost estimates.
- Preservation of original source cost and source-cost type in the normalized outputs.
- Unified schema, record-count, provider-count, duplicate, ChargeCategory and cost-field checks.
- Additional normalization guards for invalid/missing AWS billing-period dates, reversed AWS billing-period boundaries, unexpected Azure provider labels, invalid Azure usage quantities, invalid/reversed Azure charge-period timestamps, and blank Azure currency values.
- Full-dataset 21-field Mandatory evidence audit, including the verified AWS Usage-to-Usage ChargeCategory crosswalk.
- Separate inventory of all 20 Conditional and 2 Recommended columns, with applicability conservatively left undetermined where feature evidence is not established.
- Documentation of the remaining source evidence gaps and the limits of the current synthetic samples.

Local execution is still required after pulling the latest branch to regenerate outputs and confirm that the current local datasets pass the current scripts. The Conditional audit is newly added and its generated JSON/CSV are not claimed as executed until the user runs it locally.

**Week 2 status:** implementation and documentation work is prepared; final local regression run and team-member work review remain. **FOCUS 1.0 conformance remains NOT ESTABLISHED.** The current 18-column output is interim analytics staging, not a complete 43-column FOCUS 1.0 dataset.
