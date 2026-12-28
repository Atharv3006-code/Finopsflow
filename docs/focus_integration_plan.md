# FinOpsFlow — FOCUS Data Integration Plan

**Team:** 58  
**Owner:** Atharv  
**Updated:** 28 December 2026

## 1. Objective

Integrate AWS and Microsoft Azure billing data for cloud-cost analytics while targeting the published FOCUS 1.5 Cost and Usage dataset. Correctness of financial semantics and source provenance takes priority over forcing records into a common schema.

## 2. Source datasets

| Provider | Source | Records | Source columns |
|---|---|---:|---:|
| AWS | `data/aws/aws_cur_mock.csv` | 10,000 | 13 |
| Microsoft Azure | `data/raw/azure_billing_1m.csv` | 1,000,000 | 12 |

Original datasets and the shared DuckDB must remain unchanged during source auditing.

## 3. Schema distinction

The current 17-column structure is an interim project analytics schema. It is not the complete FOCUS 1.5 Cost and Usage dataset. FOCUS 1.5 defines 69 Cost and Usage columns and has mandatory, conditional and recommended requirements.

Official specification: https://focus.finops.org/docs/specification/v1-5/datasets/cost-and-usage/

## 4. Known mapping limitations

- AWS UnblendedCost is a source cost measure and cannot automatically be renamed BilledCost, ContractedCost, ListCost or EffectiveCost.
- Azure BilledCost is not sufficient evidence for ContractedCost, ListCost or EffectiveCost.
- AWS currency and verified billing-account hierarchy are not present in the currently inspected mock source.
- Azure billing-period dates are not present in the currently inspected mock source.
- Both sources lack other mandatory FOCUS dimensions/metrics, including defensible charge categorization, invoice issuer and service category.
- Billing-period and charge-period dates must not be substituted for one another.

## 5. Integration workflow

1. Audit actual source headers with `python src/focus_15_conformance_audit.py`.
2. Resolve missing source information by improving the synthetic data generator or replacing the mock source with provider exports. Retain provenance and document any generated fixture assumptions.
3. Map exact FOCUS 1.5 column IDs and data types. Apply conditional requirements according to the documented operating model.
4. Preserve source cost fields separately and derive FOCUS cost metrics only where the source evidence supports their definitions.
5. Validate nullability, allowed values, date/time formats, currency, numeric precision, completeness, correction handling and record-level cost semantics.
6. Run the official FOCUS Validator and retain the output as conformance evidence.
7. Integrate only validated provider outputs for cross-provider FOCUS analysis.

## 6. Responsibilities

| Member | Responsibility |
|---|---|
| Atharv | FOCUS 1.5 source audit, target schema, integration and final validation |
| Priyanka | AWS source enrichment and AWS mapping evidence |
| Vishnu | Azure source enrichment and Azure mapping evidence |
| Vijayasri | dbt staging and analytical models, using explicit column mappings |

## 7. Current status

The previous 17-column normalization and 1,010,000-row union remain available for interim analytics. They are not certified FOCUS 1.5 outputs.

The FOCUS 1.5 source-header audit has been added. Full conformance remains blocked by missing source information and value-level requirements. No original source dataset or shared database has been overwritten.

**Status: Audit implementation committed; source enrichment and official validation are still required.**
