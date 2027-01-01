# Azure FOCUS Normalization – Final Validation Report

**Team:** 58  
**Contributor:** Vishnu  
**Module:** Azure Billing Normalization  
**Dataset:** Synthetic Azure Billing Dataset

## 1. Objective

Validate the Azure-specific normalized output against the source CSV and exported Parquet file. This report describes the fields actually supplied by the Azure source and does not imply that unavailable fields have been generated.

## 2. Dataset and output details

- Source records: 1,000,000
- Normalized records: 1,000,000
- Parquet records: 1,000,000
- Azure output columns: 12
- Provider: Microsoft
- Billing currency: USD (1,000,000 records)
- Dataset type: synthetic mock billing data
- Validation database: in-memory DuckDB; the shared project database was not modified.

### Actual Azure output schema (12 columns)

| # | Output column |
|---:|---|
| 1 | BillingAccountId |
| 2 | SubAccountId |
| 3 | ProviderName |
| 4 | ServiceName |
| 5 | ResourceId |
| 6 | RegionName |
| 7 | ConsumedQuantity |
| 8 | ConsumedUnit |
| 9 | BillingCurrency |
| 10 | BilledCost |
| 11 | ChargePeriodStart |
| 12 | ChargePeriodEnd |

## 3. Relationship to the shared 18-column integration schema

The shared integration schema contains 18 columns and is the common downstream contract. The Azure normalization artifact currently supplies the 12 source-supported columns listed above; it is a provider-specific subset, not a completed 18-column row.

The remaining six integration-schema fields are not emitted or claimed as populated by this Azure output. In particular:

- `EffectiveCost` is not supplied by the Azure source and is not synthesized.
- `BillingPeriodStart` and `BillingPeriodEnd` are not supplied and are not synthesized.
- The source `Region` value is mapped to `RegionName`; it is not represented as a canonical `RegionId`.
- `BilledCost` and `BillingCurrency` are preserved from the source.

Any completion of the shared 18-column contract must be handled by a separately defined, evidence-based integration rule. Missing Azure values must not be fabricated merely to fill the schema.

## 4. Validation results

The latest machine-readable validation JSON contains **11 checks**. All 11 passed.

| Validation check | Result |
|---|---|
| Source vs normalized row count | PASS |
| Normalized vs Parquet row count | PASS |
| Source vs normalized BilledCost total | PASS |
| Normalized vs Parquet BilledCost total | PASS |
| No exact duplicate extra rows | PASS |
| No Parquet exact duplicate extra rows | PASS |
| Source distinctions preserved | PASS |
| Required mapped fields have no NULLs | PASS |
| No invalid charge-period rows | PASS |
| Expected 12 output columns present | PASS |
| Unavailable/forbidden fields absent | PASS |

### Key quality evidence

- Source, normalized and Parquet row counts: **1,000,000 each**
- Source, normalized and Parquet BilledCost total: **4,463,133.0793000000 USD**
- Source-to-normalized BilledCost difference: **0**
- Source duplicate extra rows: **0**
- Normalized duplicate extra rows: **0**
- Parquet duplicate extra rows: **0**
- Source distinction loss after mapping: **0**
- Required mapped-field NULL counts: **0**
- Invalid charge-period rows: **0**
- Forbidden fields found: **none**
- Overall validation: **PASS**

## 5. Conclusion

The Azure-specific 12-column output passed all 11 checks recorded in the latest validation JSON. Source row multiplicity and BilledCost totals were preserved through normalization and Parquet export. The output does not claim to populate the full 18-column integration schema, and unavailable fields remain absent rather than being fabricated.

**Overall status in the latest recorded validation evidence: PASS**

Detailed results: `docs/azure_focus_validation_results.json`.
