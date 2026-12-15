
# Billing Data Validation Report

## Project

FinOpsFlow – Cloud Cost Dashboard

## Prepared By

Vijayasri Kakarapalli

## Objective

To validate the billing dataset and check its record count, column count, missing values, and duplicate records using Python and Pandas.

## Dataset Details

- **Dataset file:** `data/billing.csv`
- **Total records:** 100,000
- **Total columns:** 44

## Validation Results

| Validation Check | Result |
|---|---|
| Dataset file exists | PASS |
| Dataset is accessible | PASS |
| Record count (100,000) | PASS |
| Column count (44) | PASS |
| Missing values | 908,640 |
| Duplicate records | 0 |
| Overall validation | PASS |

## Tools Used

- Python
- Pandas
- Git
- GitHub

## Conclusion

The billing dataset was successfully accessed and validated. It contains 100,000 records and 44 columns. A total of 908,640 missing values were identified, and no duplicate records were found.

The overall validation passed because the record count, column count, and duplicate checks passed. Missing values were reported for review and were not treated as automatic validation failures.
