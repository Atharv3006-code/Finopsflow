# AWS CUR to FOCUS 1.0 Integration – Validation Report

## 1. Objective

This report documents the AWS CUR normalization pipeline using the canonical 1-million-record synthetic AWS dataset.

The implementation produces an output compatible with the project's common 18-column integration schema. Only semantically supported source fields are mapped. Unsupported fields remain empty rather than being populated using assumptions.

The original AWS source dataset and shared DuckDB database are not modified.

## 2. Source Dataset

| Attribute | Details |
|---|---|
| Dataset | Synthetic AWS CUR |
| Source file | `data/aws/aws_cur_mock.csv` |
| Total records | 1,000,000 |
| Source columns | 13 |
| Billing period | November 2026 |
| Data type | Synthetic / Mock |
| Missing values | 0 |
| Exact duplicate records | 0 |
| Line item type | Usage (1,000,000 records) |

## 3. Implementation Files

| File | Purpose |
|---|---|
| `src/aws_focus_10_normalization.py` | Generates the 18-column AWS integration output |
| `src/validate_aws_focus_10.py` | Executes 29 validation checks |
| `docs/aws_to_focus_mapping.md` | Documents AWS source-to-FOCUS mapping |
| `docs/aws_normalization_validation_report.md` | Documents implementation and validation results |

## 4. Output Files

| File | Description |
|---|---|
| `outputs/aws_focus_integration.csv` | Common 18-column integration output |
| `outputs/aws_source_metadata.csv` | Original 13 AWS source columns retained for traceability |

Both outputs contain 1,000,000 records.

The integration output follows the existing project `outputs/` directory convention. The source metadata file preserves AWS-specific fields that cannot currently be mapped safely.

## 5. Common 18-Column Integration Schema

The integration output contains these columns in the expected order:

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

## 6. Mapping Summary

| Integration Field | AWS Source | Result |
|---|---|---|
| ProviderName | AWS dataset provenance | AWS |
| ResourceId | lineItem/ResourceId | Mapped |
| RegionId | product/region | Mapped |
| ChargeCategory | lineItem/LineItemType | Usage |
| BillingAccountId | No confirmed mapping | Unavailable |
| SubAccountId | No confirmed mapping | Unavailable |
| ServiceName | No confirmed mapping | Unavailable |
| RegionName | No confirmed mapping | Unavailable |
| ConsumedQuantity | Usage unit unavailable | Unavailable |
| ConsumedUnit | No source unit | Unavailable |
| BillingCurrency | No source currency | Unavailable |
| BilledCost | No confirmed cost mapping | Unavailable |
| ChargePeriodStart | No charge-period timestamp | Unavailable |
| ChargePeriodEnd | No charge-period timestamp | Unavailable |
| EffectiveCost | No confirmed cost mapping | Unavailable |
| ServiceCategory | No confirmed classification | Unavailable |
| BillingAccountName | No source field | Unavailable |
| SubAccountName | No source field | Unavailable |

AWS billing-period start and end dates are retained in the source metadata. They are not treated as charge-period timestamps.


## 7. Validation Results

The updated validation script completed all 29 checks successfully, including structural, data integrity, data type, date, numeric, mapping, and unsupported-field validations.

| No. | Validation Check | Result |
|---:|---|---|
| 1 | Canonical source file exists | PASS |
| 2 | Integration output file exists | PASS |
| 3 | AWS metadata file exists | PASS |
| 4 | Source has exactly 13 expected columns in the correct order | PASS |
| 5 | Source contains 1,000,000 records | PASS |
| 6 | Source contains no missing or empty values | PASS |
| 7 | Source contains no exact duplicate records | PASS |
| 8 | Output has exactly 18 expected columns in the correct order | PASS |
| 9 | Output row count matches source | PASS |
| 10 | Metadata contains all 13 original source columns in the correct order | PASS |
| 11 | Metadata row count matches source | PASS |
| 12 | Metadata preserves the complete source dataset | PASS |
| 13 | Source columns are loaded as strings | PASS |
| 14 | Output columns are loaded as strings | PASS |
| 15 | Billing period start dates are valid | PASS |
| 16 | Billing period end dates are valid | PASS |
| 17 | Billing period start dates precede end dates | PASS |
| 18 | UsageAmount contains valid numeric values | PASS |
| 19 | UnblendedRate contains valid numeric values | PASS |
| 20 | UnblendedCost contains valid numeric values | PASS |
| 21 | Numeric source values are preserved in metadata | PASS |
| 22 | ProviderName is AWS for every record | PASS |
| 23 | ResourceId is preserved | PASS |
| 24 | RegionId is preserved | PASS |
| 25 | ChargeCategory is Usage for every record | PASS |
| 26 | Account IDs and account names remain empty | PASS |
| 27 | Service name and service category remain empty | PASS |
| 28 | Region name, consumption quantity/unit and currency remain empty | PASS |
| 29 | BilledCost, EffectiveCost and charge period fields remain empty | PASS |

### Validation Summary

- Total checks: 29
- Passed: 29
- Failed: 0
- Source records: 1,000,000
- Output records: 1,000,000
- Output columns: 18

**Execution result: ALL 29 VALIDATION CHECKS PASSED.**

Additional validation confirms that billing-period dates are parseable and correctly ordered, numeric source fields contain valid values, and original numeric values are preserved in the metadata output.


## 8. Data Preservation and Limitations

The complete original 13-column AWS dataset is retained in the separate metadata output.

The following fields remain unavailable in the common integration output because the source does not provide sufficient evidence:

- Billing account hierarchy and names
- Service name and service category
- Region name
- Consumption unit and quantity mapping
- Billing currency
- BilledCost and EffectiveCost
- Charge-period timestamps

AWS `lineItem/UnblendedCost` is retained in the source metadata and is not represented as BilledCost or EffectiveCost.

The output is compatible with the proposed common 18-column integration schema, but it is not a fully populated or fully FOCUS 1.0-compliant dataset.

## 9. Database and Source Safety

- Canonical AWS source CSV was not modified.
- Shared DuckDB database was not modified.
- Integration output was generated separately.
- Original AWS source fields were preserved in metadata.
- The 10K backup dataset remains available locally and is not required as the normalization source.

## 10. Conclusion

The AWS normalization pipeline successfully processed the canonical 1-million-record synthetic AWS CUR dataset.

It generated a common 18-column integration output and a separate source metadata file. All 29 validation checks passed.

Unsupported mappings and cost fields remain unresolved until sufficient source information is available.

## 11. References

- FOCUS 1.0 Specification: https://focus.finops.org/docs/specification/v1-0/
- FOCUS 1.0 Column Definitions: https://focus.finops.org/docs/specification/v1-0/columns/