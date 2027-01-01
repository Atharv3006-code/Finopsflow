# EffectiveCost Model Validation Report

**Project:** FinOpsFlow — Team 58  
**Validation date:** 2026-12-31  
**Scope:** Synthetic AWS and Azure sample datasets

## 1. Input datasets

| Provider | Rows | Cost source | Source total |
|---|---:|---|---:|
| AWS | 10,000 | `lineItem/UnblendedCost` | 196,213.393988 |
| Microsoft Azure | 1,000,000 | `BilledCost` | 4,463,133.079300 |
| **Combined** | **1,010,000** | | **4,659,346.473288** |

Normalization completed for both inputs. Both normalized outputs had zero null `BilledCost`, zero null `EffectiveCost`, and zero null `BillingCurrency` values.

## 2. EffectiveCost processing result

- Records processed: **1,010,000**
- EffectiveCost nulls: **0**
- Non-finite EffectiveCost values: **0**
- Duplicate `(ProviderName, SourceRowNumber)` keys: **0**
- Explicit evidence-backed model input rows: **0**
- Processing validation: **PASS**
- Evidence-label validation: **PASS**

## 3. Evidence interpretation

All 1,010,000 rows currently use `SOURCE_COST_ESTIMATE` and are labelled `UNVERIFIED_SOURCE_COST_ESTIMATE`.

| Evidence status | Rows |
|---|---:|
| `NOT_VERIFIED_NO_ADJUSTMENT_EVIDENCE` (AWS) | 10,000 |
| `SOURCE_CHARGE_CATEGORY_UNAVAILABLE` (Azure) | 1,000,000 |

The AWS sample is Usage-only. For this synthetic sample, `UnblendedCost` is mapped to `BilledCost` under the documented assumption that no separate discounts, credits, taxes, or commitment amortization are represented. The Azure sample supplies `BilledCost`, but no discount, reservation, or savings-plan allocation evidence. Therefore both provider totals are retained as source-cost estimates, not represented as independently verified EffectiveCost calculations.

No discounts, commitment amortization, or allocations were invented. `EvidenceReference` is required before an explicit scenario input can be applied. The script records references but does not independently authenticate external evidence.

## 4. Unit-test result

**9/9 unit tests passed.** Tests cover the fallback estimate path, all four supported scenario rules, missing evidence references, rule/category mismatch, duplicate input keys, and non-finite output rejection.

See `evidence/effective_cost_model_unit_tests.txt`, `evidence/effective_cost_model_validation.json`, and `evidence/focus_normalization_assumptions.json`.

## 5. Conformance statement

**FOCUS conformance: NOT ESTABLISHED.**

The output is a synthetic project model with explicit assumptions and evidence labels. It must not be described as provider-verified FOCUS EffectiveCost.

## 6. Output artifacts

- `data/processed/effective_cost_model_output.csv` — generated full result (1,010,000 rows; keep out of Git if repository policy excludes generated large data).
- `data/processed/effective_cost_model_summary.json` — run summary.
- `data/processed/effective_cost_model_inputs.csv` — empty input template; populate only with row-level evidence-backed scenario inputs.
