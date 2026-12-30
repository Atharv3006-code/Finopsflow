
# AWS CUR to FOCUS 1.0 Normalization – Validation Report

## 1. Objective

This report documents the corrected AWS CUR to FOCUS 1.0 normalization process.

The implementation maps only semantically supported fields, preserves original AWS source values, validates data types and billing periods, and documents unavailable mandatory FOCUS fields.

BilledCost and EffectiveCost remain unresolved because the source does not provide sufficient evidence to map them reliably.

## 2. Source Dataset

| Attribute | Details |
|---|---|
| Dataset | Synthetic AWS CUR |
| Source file | `data/aws/aws_cur_mock_10000_backup.csv` |
| Total records | 10,000 |
| Source columns | 13 |
| Billing period | November 2026 |
| Data type | Synthetic / Mock |

The source file is explicitly included in the project so the normalization can be reproduced. The original dataset contents were not modified.

## 3. Implementation Files

| File | Purpose |
|---|---|
| `src/aws_focus_10_normalization.py` | Generates the partially mapped FOCUS 1.0 candidate |
| `src/validate_aws_focus_10.py` | Performs validation checks |
| `docs/aws_to_focus_mapping.md` | Documents the AWS-to-FOCUS mapping |
| `docs/aws_normalization_validation_report.md` | Documents normalization and validation results |
| `outputs/aws_focus_10k_candidate.csv` | Generated candidate output (local output) |

The normalization process uses a separate CSV output and does not modify the shared DuckDB database.

## 4. Normalization Results

| Attribute | Result |
|---|---:|
| Source records | 10,000 |
| Output records | 10,000 |
| Source columns | 13 |
| Output columns | 14 |
| Record count preserved | Yes |
| Original AWS cost values preserved | Yes |
| Original AWS account IDs preserved | Yes |
| Original Resource IDs preserved | Yes |

The candidate contains supported FOCUS-aligned fields and AWS-specific metadata for fields without confirmed FOCUS equivalents.

## 5. Mapping Summary

| FOCUS 1.0 Field | Source Column | Result |
|---|---|---|
| BillingPeriodStart | bill/BillingPeriodStartDate | Mapped |
| BillingPeriodEnd | bill/BillingPeriodEndDate | Mapped |
| ChargeCategory | lineItem/LineItemType | Mapped |
| RegionId | product/region | Mapped |
| ResourceId | lineItem/ResourceId | Mapped |
| ConsumedQuantity | lineItem/UsageAmount | Not mapped; unit unavailable |
| BilledCost | No confirmed source | Unavailable |
| EffectiveCost | No confirmed source | Unavailable |

AWS-specific source fields, including UsageAccountId, ProductCode, UsageType, Operation, UnblendedRate and UnblendedCost, are retained as metadata.

## 6. Validation Results

The updated validation script completed 29 checks.

| Validation Area | Result |
|---|---|
| Source text fields have string data types | PASS |
| Output text fields have string data types | PASS |
| Source has 13 expected columns | PASS |
| Source and output record counts match | PASS |
| All mapped fields exist | PASS |
| Mapped fields contain no NULL values | PASS |
| Source billing dates are valid | PASS |
| Output billing dates are valid | PASS |
| Source billing periods have start before end | PASS |
| Output billing periods have start before end | PASS |
| Billing period start preserved | PASS |
| Billing period end preserved | PASS |
| Source numeric fields are valid and non-null | PASS |
| Output numeric fields are valid and non-null | PASS |
| Resource IDs preserved | PASS |
| AWS account IDs preserved | PASS |
| Region IDs preserved | PASS |
| AWS usage amount values preserved | PASS |
| AWS unblended rate values preserved | PASS |
| AWS unblended cost values preserved | PASS |
| ChargeCategory correctly mapped | PASS |
| No exact duplicate source records | PASS |
| No exact duplicate output records | PASS |
| BilledCost not fabricated | PASS |
| EffectiveCost not fabricated | PASS |

### Validation Summary

- Total checks: 29
- Passed: 29
- Failed: 0

### Duplicate Analysis

- Exact duplicate source records: 0
- Exact duplicate output records: 0
- Unique ResourceIds: 9,993

Repeated ResourceIds are allowed because a resource can have multiple billing records.

## 7. Billing Period and Data Type Validation

The source and output billing dates were successfully parsed.

- Billing period start: 2026-11-01 00:00:00
- Billing period end: 2026-12-01 00:00:00
- All billing periods have start before end.
- Text identifiers are preserved as strings.
- UsageAmount, UnblendedRate and UnblendedCost are validated as numeric values.

## 8. Unavailable Mandatory FOCUS Fields

The current AWS source dataset does not provide sufficient information to populate all mandatory FOCUS 1.0 fields.

Important unavailable fields include:

- BilledCost
- EffectiveCost
- BillingCurrency
- ChargePeriodStart
- ChargePeriodEnd
- BillingAccountId
- BillingAccountName
- Provider
- Publisher
- InvoiceIssuer
- ServiceCategory
- ServiceName

These fields have not been fabricated or populated using unsupported assumptions.

## 9. Cost Handling

AWS `lineItem/UnblendedCost` is preserved as `AwsUnblendedCost`.

It is not mapped to:

- FOCUS BilledCost
- FOCUS EffectiveCost

The source does not provide sufficient evidence to establish the required invoicing-basis and amortized cost semantics.

No normalized FOCUS cost values have been generated.

## 10. Limitations

1. The source dataset is synthetic and usage-only.
2. Billing currency is unavailable.
3. Charge-period timestamps are unavailable.
4. Billing account hierarchy is not confirmed.
5. BilledCost and EffectiveCost cannot be derived reliably.
6. ServiceName and other provider-related classifications require further source validation.

Therefore, the generated output is a partially mapped FOCUS 1.0 candidate, not a fully FOCUS 1.0 compliant dataset.

## 11. Database and Source Safety

- Original AWS source CSV was not modified.
- Shared DuckDB database was not modified.
- Candidate output was generated in a separate `outputs` directory.
- Original AWS cost values were retained for traceability.
- The 1-million-record AWS dataset and its Parquet file were not modified.

## 12. Conclusion

The corrected AWS CUR normalization implementation successfully processed 10,000 source records and generated a separate candidate output.

All 29 implemented validation checks passed.

The implementation follows the team's requirement to use FOCUS 1.0, avoid fabricated cost values, preserve original source information, and document unavailable mandatory fields.

Further source information is required before the dataset can be converted into a fully FOCUS 1.0 compliant dataset.

## 13. References

- FOCUS 1.0 Specification: https://focus.finops.org/docs/specification/v1-0/
- FOCUS 1.0 Column Definitions: https://focus.finops.org/docs/specification/v1-0/columns/
