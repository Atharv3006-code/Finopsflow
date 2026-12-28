# AWS CUR to FOCUS 1.0 Normalization – Validation Report

## 1. Objective

This report documents the corrected AWS CUR to FOCUS 1.0 normalization process.

The implementation maps only semantically supported fields, preserves original AWS source values, and documents unavailable mandatory FOCUS fields.

The previous provisional cost mappings have been superseded. AWS UnblendedCost is not treated as FOCUS BilledCost or EffectiveCost.

## 2. Source Dataset

| Attribute | Details |
|---|---|
| Dataset | Synthetic AWS CUR |
| Source file | `data/aws/aws_cur_mock_10000_backup.csv` |
| Total records | 10,000 |
| Source columns | 13 |
| Billing period | November 2026 |
| Data type | Synthetic / Mock |

The original source dataset was not modified.

## 3. Implementation Files

| File | Purpose |
|---|---|
| `src/aws_focus_10_normalization.py` | Generates the partially mapped FOCUS 1.0 candidate |
| `src/validate_aws_focus_10.py` | Performs reproducible validation checks |
| `docs/aws_to_focus_mapping.md` | Documents the corrected AWS-to-FOCUS mapping |
| `outputs/aws_focus_10k_candidate.csv` | Generated candidate output |

The implementation uses a separate CSV output and does not modify the shared DuckDB database.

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

The validation script completed 13 checks.

| Validation Check | Result |
|---|---|
| Source and output record counts match | PASS |
| Mapped fields contain no NULL values | PASS |
| Billing period start preserved | PASS |
| Billing period end preserved | PASS |
| Resource IDs preserved | PASS |
| AWS costs preserved | PASS |
| AWS accounts preserved | PASS |
| ChargeCategory correctly mapped | PASS |
| Region IDs preserved | PASS |
| No exact duplicate source records | PASS |
| No exact duplicate output records | PASS |
| BilledCost not fabricated | PASS |
| EffectiveCost not fabricated | PASS |

### Validation Summary

- Total checks: 13
- Passed: 13
- Failed: 0

### Duplicate Analysis

- Exact duplicate source records: 0
- Exact duplicate output records: 0
- Unique ResourceIds: 9,993

Repeated ResourceIds are allowed because a resource can have multiple billing records.

## 7. Unavailable Mandatory FOCUS Fields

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

## 8. Cost Handling

AWS `lineItem/UnblendedCost` is preserved as `AwsUnblendedCost`.

It is not mapped to:

- FOCUS BilledCost
- FOCUS EffectiveCost

The source does not provide sufficient evidence to establish the required invoicing-basis and amortized cost semantics.

No normalized FOCUS cost values have been generated.

## 9. Limitations

1. The source dataset is synthetic and usage-only.
2. Billing currency is unavailable.
3. Charge-period timestamps are unavailable.
4. Billing account hierarchy is not confirmed.
5. BilledCost and EffectiveCost cannot be derived reliably.
6. ServiceName and other provider-related classifications require further source validation.

Therefore, the generated output is a partially mapped FOCUS 1.0 candidate, not a fully FOCUS 1.0 compliant dataset.

## 10. Database and Source Safety

- Original AWS source CSV was not modified.
- Shared DuckDB database was not accessed by the corrected normalization script.
- Candidate output was generated in a separate `outputs` directory.
- Original AWS cost values were retained for traceability.

## 11. Conclusion

The corrected AWS CUR normalization implementation successfully processed 10,000 source records and generated a separate candidate output.

All 13 implemented validation checks passed.

The implementation follows the team's requirement to use FOCUS 1.0, avoid fabricated cost values, preserve original source information, and document unavailable mandatory fields.

Further source information is required before the dataset can be converted into a fully FOCUS 1.0 compliant dataset.

## 12. References

- FOCUS 1.0 Specification: https://focus.finops.org/docs/specification/v1-0/
- FOCUS 1.0 Column Definitions: https://focus.finops.org/docs/specification/v1-0/columns/
