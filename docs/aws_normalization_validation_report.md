# AWS FOCUS 1.0 Integration - Validation Report

## 1. Objective

This report documents the AWS Cost and Usage Report (CUR) normalization process into a common 18-column FOCUS 1.0 staging schema.

The implementation follows these principles:

- Preserve the original AWS source data.
- Map only fields supported by available source evidence.
- Preserve AWS-specific fields in source metadata.
- Do not fabricate unavailable FOCUS values.
- Validate output against the actual selected source record count.
- Keep the shared DuckDB database unchanged.

**Important:** This is a partially mapped FOCUS 1.0 staging dataset, not a fully FOCUS 1.0-compliant dataset.

## 2. Source Dataset

The established canonical source path is:

`data/aws/aws_cur_mock.csv`

The local inspection and execution identified the following:

| Property | Observed result |
|---|---:|
| Source records | 1,000,000 |
| Source columns | 13 |
| Missing values | 0 |
| Exact duplicate records | 0 |
| Unique AWS services | 5 |
| Unique AWS accounts | 5 |
| Line item types | Usage only |
| Billing period | November 2026 |
| Dataset type | Synthetic / Mock |

### Dataset discrepancy

The earlier AWS mapping documentation references a separate 10,000-record file:

`data/aws/aws_cur_mock_10000_backup.csv`

The two local datasets have the same 13 column names and matching string-loaded column types, but their sample records and cost totals differ.

| Property | Canonical file | 10K backup |
|---|---:|---:|
| Records | 1,000,000 | 10,000 |
| Columns | 13 | 13 |
| Missing values | 0 | 0 |
| Exact duplicates | 0 | 0 |
| UnblendedCost total | 19,495,631.614647 | 196,213.393988 |

The first 10,000 records of the canonical dataset are not identical to the backup dataset.

Git history confirms that the backup file existed in commit `0a16c8a`. It was not present under `data/aws/` in commit `1e1705d`.

The original reason for creating the backup and its final approval status have not been conclusively established.

**Both datasets remain unchanged.** The established canonical path has not been replaced. The final approved dataset remains subject to confirmation by the team lead.

## 3. Implementation Files

| File | Purpose |
|---|---|
| `src/aws_focus_10_normalization.py` | AWS CUR normalization |
| `src/test_aws_normalization.py` | Automated unit tests |
| `src/validate_aws_focus_10.py` | Integration validation |
| `docs/aws_to_focus_mapping.md` | AWS-to-FOCUS mapping decisions |
| `outputs/aws_focus_integration.csv` | Normalized integration output |
| `outputs/aws_source_metadata.csv` | Preserved original AWS source fields |

## 4. Generated Output Files

The normalizer was executed against the established local canonical source.

| Property | Integration output | Source metadata |
|---|---:|---:|
| File | `aws_focus_integration.csv` | `aws_source_metadata.csv` |
| Records | 1,000,000 | 1,000,000 |
| Columns | 18 | 13 |

The output and metadata record counts match the selected local source.

These results describe the current local execution and do not resolve the outstanding dataset approval discrepancy.

## 5. Common FOCUS 1.0 Staging Schema

The normalized output contains these 18 columns:

1. BillingAccountId
2. SubAccountId
3. ProviderName
4. ServiceName
5. ResourceId
6. RegionName
7. ConsumedQuantity
8. ConsumedUnit
9. BillingCurrency
10. BilledCost
11. ChargePeriodStart
12. ChargePeriodEnd
13. EffectiveCost
14. ServiceCategory
15. ChargeCategory
16. BillingAccountName
17. SubAccountName
18. RegionId

Unsupported fields remain empty instead of receiving fabricated values.

## 6. AWS-to-FOCUS Mapping Summary

| AWS CUR source field | FOCUS target | Decision |
|---|---|---|
| `lineItem/LineItemType` | ChargeCategory | Observed Usage records map to Usage |
| `lineItem/ResourceId` | ResourceId | Preserve resource identifier |
| `product/region` | RegionId | Preserve AWS region identifier |
| `lineItem/UsageAccountId` | No confirmed target | Preserve in metadata |
| `lineItem/ProductCode` | No confirmed target | Preserve in metadata |
| `product/servicecode` | No confirmed target | Preserve in metadata |
| `lineItem/UsageAmount` | No confirmed target | Preserve in metadata; unit unavailable |
| `lineItem/UsageType` | No confirmed target | Preserve in metadata |
| `lineItem/Operation` | No confirmed target | Preserve in metadata |
| `lineItem/UnblendedRate` | No confirmed target | Preserve in metadata |
| `lineItem/UnblendedCost` | No confirmed target | Preserve in metadata |

### ProductCode and servicecode decision

The preliminary column analysis suggested that ProductCode could potentially map to ServiceName. However, the later mapping analysis did not establish a confirmed semantic mapping.

Therefore:

- ProductCode is preserved in the original AWS metadata.
- servicecode is preserved in the original AWS metadata.
- Neither field is currently mapped to ServiceName.
- Their matching values alone are not sufficient evidence of FOCUS semantic equivalence.

### Cost mapping decision

AWS `UnblendedCost` is not mapped to FOCUS `BilledCost` or `EffectiveCost`.

The source does not establish the required semantic equivalence. The original cost values are preserved in metadata.

## 7. Validation Results

The current validator performs 29 checks.

| No. | Validation check | Result |
|---:|---|---|
| 01 | Canonical source file exists | PASS |
| 02 | Integration output file exists | PASS |
| 03 | AWS metadata file exists | PASS |
| 04 | Source contains records | PASS |
| 05 | Source has exactly 13 expected columns | PASS |
| 06 | Output has exactly 18 expected columns | PASS |
| 07 | Metadata preserves the 13 source columns | PASS |
| 08 | Output record count matches selected source | PASS |
| 09 | Metadata record count matches selected source | PASS |
| 10 | Metadata exactly preserves original source | PASS |
| 11 | Source contains no exact duplicate records | PASS |
| 12 | Source contains no empty values | PASS |
| 13 | Source columns are loaded as strings | PASS |
| 14 | Output columns are loaded as strings | PASS |
| 15 | Metadata columns are loaded as strings | PASS |
| 16 | Billing period start dates are valid | PASS |
| 17 | Billing period end dates are valid | PASS |
| 18 | Billing period start dates precede end dates | PASS |
| 19 | UsageAmount contains valid numeric values | PASS |
| 20 | UnblendedRate contains valid numeric values | PASS |
| 21 | UnblendedCost contains valid numeric values | PASS |
| 22 | Numeric source values are preserved in metadata | PASS |
| 23 | ProviderName is AWS for every record | PASS |
| 24 | ResourceId is preserved | PASS |
| 25 | RegionId is preserved | PASS |
| 26 | ChargeCategory is Usage for every record | PASS |
| 27 | AWS ProductCode is preserved in metadata | PASS |
| 28 | AWS servicecode is preserved in metadata | PASS |
| 29 | All unsupported FOCUS fields remain empty | PASS |

### Validation execution summary

- Checks passed: 29/29
- Checks failed: 0/29
- Source records: 1,000,000
- Output records: 1,000,000
- Output columns: 18

**ALL 29 VALIDATION CHECKS PASSED** for the current local source and generated output.

The expected row count is dynamically derived from the selected source dataset. It is not hardcoded to 10,000 or 1,000,000.

## 8. Automated Unit Test Results

The following command was executed:

`python -m unittest src.test_aws_normalization -v`

Result:

- Tests executed: 14
- Tests passed: 14
- Tests failed: 0

The tests cover schema correctness, record counts, metadata preservation, supported mappings, unsupported fields, and source duplicate checks.

## 9. Data Integrity and Database Safety

The normalization implementation:

- Does not modify the original AWS CSV.
- Does not modify the separate 10K backup.
- Preserves original AWS source fields in metadata.
- Does not modify the shared DuckDB database.
- Does not truncate the 1M-record dataset.
- Does not silently switch to the 10K backup.

The dataset approval discrepancy remains open and must be resolved before the canonical input is finalized.

## 10. Limitations and Pending Confirmation

The available AWS source does not provide enough confirmed information to populate all mandatory FOCUS fields.

The following information requires further investigation:

- Billing account hierarchy and names.
- Billing currency.
- Supported service classification and ServiceName mapping.
- Consumed unit.
- BilledCost and EffectiveCost semantic mapping.
- Individual charge-period timestamps.
- Other unavailable mandatory FOCUS fields.

The final canonical dataset approval also remains pending team-lead confirmation.

## 11. Conclusion

The current AWS normalization pipeline successfully generated an 18-column staging output and preserved the original AWS source data in metadata.

The current local execution passed all 29 integration validation checks and all 14 automated unit tests.

However, the local canonical file contains 1,000,000 records, while the team lead has identified a 10,000-record expectation. Both datasets remain unchanged while this discrepancy is investigated.

The implementation should be considered validated against the current local source, but final dataset approval and source-dependent integration closure remain pending.

## 12. References

- FOCUS 1.0 Specification: https://focus.finops.org/docs/specification/v1-0/
- FOCUS 1.0 Column Definitions: https://focus.finops.org/docs/specification/v1-0/columns/
- FOCUS 1.0 Changelog: https://focus.finops.org/docs/specification/v1-0/changelog/