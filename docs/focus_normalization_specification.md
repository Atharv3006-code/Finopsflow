# FinOpsFlow — FOCUS Normalization Specification

**Team:** 58  
**Week:** 2  
**Owner:** Atharv  
**Updated:** 28 December 2026

## 1. Target standard

The project target is **FOCUS 1.0 — Cost and Usage dataset**. The official FOCUS 1.0 column library defines 43 columns. The project must use the exact FOCUS 1.0 column IDs, definitions, data types, and feature requirements.

Official specification: https://focus.finops.org/docs/specification/v1-0/columns/

## 2. Source datasets

- AWS: `data/aws/aws_cur_mock.csv` — 10,000 rows, 13 source columns.
- Azure: `data/raw/azure_billing_1m.csv` — 1,000,000 rows, 12 source columns.
- Reference dataset: `data/billing.csv` — existing 100,000-row FOCUS reference dataset.

These existing datasets remain the project inputs. This correction does not replace them or import an external dataset.

## 3. Mapping rules

1. Use FOCUS 1.0 column IDs and meanings; do not use later-version columns.
2. Treat source-field matches as candidates until their semantics and values are verified.
3. Keep AWS `UnblendedCost` distinct from FOCUS `BilledCost` and `EffectiveCost` unless the source evidence supports the relevant definition.
4. Keep Azure `BilledCost` distinct from `EffectiveCost`; do not assume they are interchangeable.
5. Keep BillingPeriodStart/End separate from ChargePeriodStart/End.
6. Apply mandatory, conditional, and recommended feature requirements from FOCUS 1.0.
7. Do not invent missing values to fill required columns. Record unresolved gaps and preserve source provenance.

## 4. Validation

`src/focus_10_conformance_audit.py` checks source headers against the 43 FOCUS 1.0 Cost and Usage column IDs and reports candidate mapping gaps. It is not the official FOCUS Validator and does not certify conformance.

Full validation must also check values, nullability, data types, formats, allowed values, cost semantics, conditional features, and dataset-level requirements using the FOCUS 1.0 specification and official validator.

## 5. Current status

The existing 17-column unified output is an interim project analytics structure, not the complete FOCUS 1.0 Cost and Usage dataset. Full FOCUS 1.0 conformance has not yet been established.

Original source datasets and the shared DuckDB must remain unchanged during the audit.
