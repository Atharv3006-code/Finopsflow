# FinOpsFlow — FOCUS Normalization Specification

**Team:** 58  
**Week:** 2  
**Owner:** Atharv  
**Updated:** 28 December 2026

## 1. Target standard

The implementation target is the published **FOCUS 1.5 Cost and Usage dataset**.

FOCUS 1.5 defines 69 columns for Cost and Usage. The previous 17-column project schema is an interim analytics staging schema only; it is not the complete FOCUS schema and must not be represented as FOCUS-conformant.

Official specification: https://focus.finops.org/docs/specification/v1-5/datasets/cost-and-usage/

## 2. Source datasets

### AWS mock CUR
- File: `data/aws/aws_cur_mock.csv`
- Records: 10,000
- Source columns: 13
- Cost measure: `lineItem/UnblendedCost`
- Account-like field: `lineItem/UsageAccountId`
- Service: `product/servicecode`
- Resource: `lineItem/ResourceId`
- Usage quantity: `lineItem/UsageAmount`
- All rows are usage line items.
- Currency is not explicitly present in the inspected source schema.

### Azure mock billing
- File: `data/raw/azure_billing_1m.csv`
- Records: 1,000,000
- Source columns: 12
- Cost measure: `BilledCost`
- Billing and subaccount IDs are present.
- Service, resource, region, usage quantity/unit and charge-period dates are present.
- Billing currency is USD.
- Separate billing-period dates are not present in the inspected source schema.

## 3. Mapping rules

1. Map only fields whose source meaning is supported.
2. AWS `UsageAccountId` is not automatically a billing account ID. It may be used as SubAccountId only after account-hierarchy semantics are documented.
3. AWS `UnblendedCost` remains a provider source measure. It must not be relabeled as BilledCost, ContractedCost, ListCost or EffectiveCost without supporting evidence.
4. Azure `BilledCost` remains BilledCost. It does not establish ContractedCost, ListCost or EffectiveCost by itself.
5. BillingPeriodStart/End and ChargePeriodStart/End remain distinct.
6. Missing source information remains missing and is recorded as a conformance gap. No arbitrary values are introduced to satisfy required columns.
7. FOCUS column IDs, data types, allowed values, nullability and conditional requirements must follow the published 1.5 specification.

## 4. Validation

The new `src/focus_15_conformance_audit.py` performs a source-header audit against the official Cost and Usage column inventory and identifies mandatory fields that have no direct source mapping.

This audit is an initial gap detector only. It is not a value-level FOCUS validator and does not certify conformance. Full validation must additionally cover required values, conditional operating-model features, null handling, date/time and numeric formats, currency semantics, charge categorization, cost calculations, dataset completeness and correction handling. The official FOCUS Validator result must be retained as evidence.

## 5. Integrity and completion criteria

- Original source datasets and shared DuckDB remain unchanged during the audit.
- Corrected source fixtures are written separately and retain provenance.
- Cost metrics are never substituted for one another merely to fill a mandatory column.
- A dataset is labelled FOCUS 1.5 conformant only after the applicable official validator succeeds.
- The existing 17-column output may continue to support interim analytics, but it must be labelled as project staging data.

## 6. Current status

**FOCUS 1.5 target established. Source audit implemented. Full conformance is not yet achieved.**

The remaining work is to enrich or replace the synthetic source data with defensible values for mandatory FOCUS fields, then implement and run the complete provider-specific normalization and official validation.
