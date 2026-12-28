
"""
SUPERSEDED VALIDATION SCRIPT - DO NOT EXECUTE.

The previous version:
1. Used provisional BilledCost and EffectiveCost mappings.
2. Compared AWS UnblendedCost with FOCUS BilledCost.
3. Joined source and normalized records using ResourceId alone.
4. Assumed ResourceId uniqueness.

These assumptions are not valid for the corrected FOCUS 1.0 work.

The corrected validation script is:

    src/validate_aws_focus_10.py

Automated tests:

    python -m unittest src.test_aws_normalization -v

The corrected scripts use the original 10,000-record CSV
and do not access the shared DuckDB database.
"""


def main():
    raise RuntimeError(
        "This script is superseded. "
        "Use src/validate_aws_focus_10.py instead."
    )


if __name__ == "__main__":
    main()
