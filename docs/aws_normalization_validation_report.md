
# AWS FOCUS Interim Normalization Validation Report

**Project:** FinOpsFlow  
**Provider:** Amazon Web Services (AWS)  
**Date:** 31 December 2026  
**Schema:** `finopsflow-interim-18-v1`  
**Conformance status:** NOT ESTABLISHED

## 1. Objective

Normalize the canonical AWS CUR mock dataset into the project's
common interim 18-column integration schema.

The normalization preserves the original AWS source fields in a
separate metadata output and avoids inventing unsupported billing
values.

This is an interim integration mapping, not a claim of complete
FOCUS 1.0 conformance.

## 2. Source dataset

| Property | Verified value |
|---|---|
| Canonical path | `data/aws/aws_cur_mock.csv` |
| Records | 10,000 |
| Source columns | 13 |
| Duplicate records | 0 |
| Missing/empty source values | 0 |
| Line item type | Usage |

The 10,000-record dataset is byte-for-byte identical to the dataset
previously committed in Git commit `0a16c8a`.

Git blob hash:
`59ac5804a6d75cfa04476b9447e18814eecfdf0b`

The previously inspected 1,000,000-record dataset was preserved
separately as `data/aws/aws_cur_mock_1m_preserved.csv`.
It was not deleted.

## 3. Output files

| File | Records | Columns |
|---|---:|---:|
| `outputs/aws_focus_integration.csv` | 10,000 | 18 |
| `outputs/aws_source_metadata.csv` | 10,000 | 13 |

The metadata output retains all original AWS source columns and
values without modification.

## 4. Common integration schema

The output uses the following exact column order:

1. ProviderName
2. ChargeCategory
3. BillingAccountId
4. SubAccountId
5. ServiceName
6. ResourceId
7. RegionName
8. ConsumedQuantity
9. ConsumedUnit
10. BillingPeriodStart
11. BillingPeriodEnd
12. ChargePeriodStart
13. ChargePeriodEnd
14. BillingCurrency
15. BilledCost
16. EffectiveCost
17. SourceCost
18. SourceCostType

## 5. AWS source-to-output mapping

| Integration field | AWS source field / value | Treatment |
|---|---|---|
| ProviderName | Constant `AWS` | Mapped |
| ChargeCategory | `lineItem/LineItemType` | Usage |
| BillingAccountId | Not established | Blank |
| SubAccountId | `lineItem/UsageAccountId` | Mapped |
| ServiceName | `product/servicecode` | Mapped |
| ResourceId | `lineItem/ResourceId` | Mapped |
| RegionName | `product/region` | Mapped |
| ConsumedQuantity | `lineItem/UsageAmount` | Mapped |
| ConsumedUnit | Not supplied | Blank |
| BillingPeriodStart | `bill/BillingPeriodStartDate` | Mapped |
| BillingPeriodEnd | `bill/BillingPeriodEndDate` | Mapped |
| ChargePeriodStart | Not supplied | Blank |
| ChargePeriodEnd | Not supplied | Blank |
| BillingCurrency | Not established | Blank |
| BilledCost | Not established | Blank |
| EffectiveCost | Not established | Blank |
| SourceCost | `lineItem/UnblendedCost` | Preserved |
| SourceCostType | Constant `UnblendedCost` | Identifies source measure |

### ProductCode versus servicecode decision

`product/servicecode` is mapped to the common `ServiceName` field.

`lineItem/ProductCode` is not substituted for ServiceName.
It remains preserved in `outputs/aws_source_metadata.csv`.

Both original AWS fields are retained for traceability.

## 6. Cost handling

The AWS source provides `lineItem/UnblendedCost`.

The normalizer preserves this value as `SourceCost` and identifies
its meaning through `SourceCostType = UnblendedCost`.

It does not automatically treat UnblendedCost as BilledCost or
EffectiveCost.

BilledCost and EffectiveCost remain blank because their values
have not been established by the current approved mapping.

## 7. Validation results

### Normalizer execution

- Source records: 10,000
- Source columns: 13
- Integration records: 10,000
- Integration columns: 18
- Metadata records: 10,000

### Unit tests

Command:

`python -m unittest src.test_aws_normalization -v`

Result:

- Tests executed: 19
- Passed: 19
- Failed: 0

### Integration validation

Command:

`python src/validate_aws_focus_10.py`

| Validation | Result |
|---|---:|
| Total checks | 29 |
| Passed | 29 |
| Failed | 0 |

Final execution message:

`ALL 29 VALIDATION CHECKS PASSED.`

Validation covers source and output schemas, expected record counts,
metadata preservation, source data quality, field mappings, cost
semantics and unsupported-field handling.

## 8. Data protection

- The original 1,000,000-record dataset was preserved separately.
- The 10,000-record canonical dataset was not modified by normalization.
- The original AWS source fields were retained in the metadata output.
- The existing DuckDB database was not modified by this normalization.
- Unsupported billing values were not fabricated.

## 9. Limitations and conformance

The 18-column structure is the project's interim integration schema.
It is not the complete 43-column FOCUS 1.0 schema.

FOCUS 1.0 conformance has not been established.

Further confirmation is required for fields that are not present in
the AWS source, including billing account identity, billing currency,
charge-period dates and the semantics of billed and effective costs.

## 10. Conclusion

The AWS interim normalization pipeline successfully generated the
common 18-column integration output from the 10,000-record canonical
AWS dataset.

All 19 unit tests passed and all 29 integration validation checks
passed.

The original source metadata was preserved, and unsupported cost
fields were left blank rather than fabricated.

**Status:** Normalization and validation completed. Final branch
synchronization and team-lead review remain pending.
