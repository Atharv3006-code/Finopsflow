# FinOpsFlow — FOCUS Data Integration Plan

**Team:** 58  
**Week:** 2  
**Owner:** Atharv  
**Updated:** 28 December 2026

## 1. Objective

Integrate the existing AWS and Microsoft Azure billing datasets into a common structure using the project's required **FOCUS 1.0 Cost and Usage dataset**.

## 2. Existing data sources

| Provider | Source file | Records | Source columns |
|---|---|---:|---:|
| AWS | `data/aws/aws_cur_mock.csv` | 10,000 | 13 |
| Azure | `data/raw/azure_billing_1m.csv` | 1,000,000 | 12 |
| Reference | `data/billing.csv` | 100,000 | 44 |

These are the existing project datasets. They must not be replaced or overwritten.

## 3. Target schema

FOCUS 1.0 Cost and Usage defines 43 columns. The normalization must follow the exact FOCUS 1.0 column IDs, definitions, data types, and mandatory/conditional/recommended feature levels.

Official column library: https://focus.finops.org/docs/specification/v1-0/columns/

The existing 17-column unified schema is retained as interim project analytics output only. It must not be labelled as the complete FOCUS 1.0 schema or as FOCUS-conformant.

## 4. Integration workflow

1. Inspect the existing AWS and Azure source headers and values.
2. Map only fields whose source meaning is supported by FOCUS 1.0.
3. Keep billing-period and charge-period timestamps distinct.
4. Preserve source cost measures and validate their meaning before mapping them to FOCUS cost metrics.
5. Keep unavailable fields unresolved; do not populate arbitrary constants.
6. Normalize data types and formats according to FOCUS 1.0.
7. Reconcile source and normalized row counts and provider cost totals.
8. Run the official FOCUS Validator and retain its result before claiming conformance.

## 5. Cost handling

- AWS `lineItem/UnblendedCost` remains an AWS source measure; do not automatically relabel it as FOCUS BilledCost or EffectiveCost.
- Azure `BilledCost` remains the source billed measure; do not automatically copy it to EffectiveCost.
- Do not aggregate currencies without a verified currency conversion process.
- Document any supported derivation and retain the original source measure.

## 6. Responsibilities

| Member | Responsibility |
|---|---|
| Atharv | FOCUS 1.0 mapping review, integration coordination and validation |
| Priyanka | AWS source mapping and validation |
| Vishnu | Azure source mapping and validation |
| Vijayasri | dbt staging and analytical models |

## 7. Current status

The previous 17-column integration remains available for interim analytics. FOCUS 1.0 source-field audit and full value-level validation are separate pending steps. No claim of full FOCUS 1.0 conformance is made yet.
