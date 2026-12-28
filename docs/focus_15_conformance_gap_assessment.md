# FOCUS 1.5 Conformance Gap Assessment

**Team:** 58  
**Owner:** Atharv  
**Date:** 28 December 2026  
**Target dataset:** FOCUS 1.5 Cost and Usage

## 1. Specification baseline

This project now targets the published FOCUS 1.5 specification, not an informal 17-column approximation.

The official Cost and Usage dataset defines 69 columns. The project’s previous 17-column schema is retained only as an interim analytics staging schema. It must not be described as a FOCUS-conformant dataset.

Official references:
- Specification 1.5: https://focus.finops.org/docs/specification/v1-5/
- Cost and Usage dataset: https://focus.finops.org/docs/specification/v1-5/datasets/cost-and-usage/
- Data Model: https://focus.finops.org/docs/specification/v1-5/datasets/

## 2. Current source limitations

The existing AWS mock CUR file has 13 source columns and 10,000 usage-only records. Based on the source-field review, it provides account usage ID, usage quantity, service code, resource ID, region, billing-period dates and UnblendedCost. It does not currently provide defensible source values for several mandatory FOCUS fields, including BilledCost, BillingAccountId, BillingCurrency, ChargeCategory, ChargePeriodStart/End, ContractedCost, InvoiceIssuerName, ListCost, PricingQuantity/PricingUnit and ServiceCategory.

The existing Azure mock file has 12 source columns and 1,000,000 records. It provides billing/subaccount IDs, service/resource/region, usage quantity/unit, charge-period dates, BillingCurrency and BilledCost. It does not currently provide separate BillingPeriodStart/End or defensible values for several mandatory fields such as ChargeCategory, ContractedCost, InvoiceIssuerName, ListCost, PricingQuantity/PricingUnit and ServiceCategory.

These are source-data gaps, not merely missing output column names.

## 3. Cost semantics

- AWS UnblendedCost is preserved as a source measure. It is not relabeled as BilledCost, ContractedCost, ListCost or EffectiveCost without supporting semantics.
- Azure BilledCost is preserved as the source billed measure. It is not automatically treated as ContractedCost, ListCost or EffectiveCost.
- EffectiveCost must reflect the FOCUS definition and relevant discount/commitment allocation. The earlier direct-copy approach is provisional staging logic only and is not accepted as proof of FOCUS conformance.
- Missing currency, invoice, account hierarchy, charge category and date values must not be guessed or populated with arbitrary constants.

## 4. Correct implementation sequence

1. Run `python src/focus_15_conformance_audit.py` to inspect the actual source file headers and identify source-field gaps.
2. Update the synthetic source-data generators (or replace mock files with authoritative provider exports) to include the information needed for the chosen operating model.
3. Define source provenance and documented derivations for every mapped FOCUS column.
4. Build provider-specific FOCUS 1.5 Cost and Usage outputs using the exact 69 official column IDs, applying conditional requirements only when the operating model includes those features.
5. Validate value-level constraints, null handling, dates, numeric/currency formats, charge semantics, data completeness and cost reconciliation.
6. Run the official FOCUS Validator and retain its report. The local source audit is not a substitute for this validator.

## 5. Integrity rules

- Never fill missing mandatory values with invented constants simply to pass a schema check.
- Never rename a provider cost metric to a different FOCUS cost metric without semantic evidence.
- Never equate billing-period dates with charge-period dates.
- Never infer an AWS billing account from a usage account unless the source hierarchy proves that relationship.
- Preserve original source datasets and the shared DuckDB. Write corrected source fixtures and normalized outputs to separate paths until validated.
- Report a dataset as conformant only after the applicable official validation succeeds.

## 6. Current status

**Status: FOCUS 1.5 target established; source-data audit implemented; full conformance is not yet achieved.**

The next blocker is enriching or replacing the source data with defensible values for mandatory FOCUS fields. The existing 17-column output remains available for interim project analytics, but must not be presented as a fully FOCUS-compliant dataset.
