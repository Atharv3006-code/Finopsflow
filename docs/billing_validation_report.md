# Billing Data Validation Report

## Project

FinOpsFlow – Cloud Cost Dashboard

## Prepared By

Vijayasri Kakarapalli

## Objective

To validate the billing dataset using Python and Pandas.

## Dataset Details

- **Dataset file:** data/raw/focus_sample_100000_data.csv
- **Total records:** 100,000
- **Total columns:** 44

## Validation Results

| Validation Check | Result |
|---|---|
| Dataset file exists | PASS |
| Dataset is accessible | PASS |
| Record count (100,000) | PASS |
| Column count (44) | PASS |
| Duplicate check (0 duplicates) | PASS |
| Missing values | 908,640 |
| Overall validation | PASS |

## Tools Used

- Python
- Pandas
- Git
- GitHub

## Conclusion

The billing dataset was accessed and validated successfully. It contains 100,000 records and 44 columns. The dataset has 908,640 missing values and no duplicate records.

The overall validation passed because the record count, column count, and duplicate checks passed. Missing values were reported for review and were not treated as automatic failures.