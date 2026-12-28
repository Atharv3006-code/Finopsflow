
"""
SUPERSEDED SCRIPT - DO NOT EXECUTE.

This implementation used provisional AWS CUR to FOCUS mappings.

It incorrectly assumed:
- AWS UnblendedCost = FOCUS BilledCost
- AWS UnblendedCost = FOCUS EffectiveCost
- AWS ProductCode = FOCUS ServiceName

It also modified the shared DuckDB staging table.

The corrected implementation is:

    src/aws_focus_10_normalization.py

The corrected implementation reads the original 10,000-record
AWS CUR CSV and writes a separate candidate output.

It does not access or modify the shared DuckDB database.

Refer to:
    docs/aws_to_focus_mapping.md
    docs/aws_normalization_validation_report.md
"""

def main():
    raise RuntimeError(
        "This script is superseded. "
        "Use src/aws_focus_10_normalization.py instead."
    )


if __name__ == "__main__":
    main()
