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

The Week 2 normalization pipeline now produces a 17-column common analytics structure. To make the synthetic sample usable for integration testing, it applies explicitly declared assumptions:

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

The previous 17-column output remains an interim analytics structure only.
