***# AWS FOCUS Normalization – Validation Report***



***## 1. Objective***



***The objective of this report is to document the implementation and validation of the AWS billing data normalization process. The AWS Cost and Usage Report (CUR) data is transformed into a common FOCUS-aligned staging structure for further analysis.***



***## 2. Dataset Overview***



***- \*\*Source:\*\* Synthetic AWS CUR dataset***

***- \*\*Total records:\*\* 1,000,000***

***- \*\*Source columns:\*\* 13***

***- \*\*Billing period:\*\* November 2026***

***- \*\*AWS accounts:\*\* 5***

***- \*\*AWS services:\*\* 5***

***- \*\*AWS regions:\*\* 4***

***- \*\*Source table:\*\* `aws\_billing`***

***- \*\*Normalized table:\*\* `aws\_focus\_staging`***



***The original AWS billing table is preserved. Normalization is performed into a separate staging table.***



***## 3. Normalized Columns***



***The `aws\_focus\_staging` table contains the following columns:***



***- BillingPeriodStart***

***- BillingPeriodEnd***

***- ChargeCategory***

***- ServiceName***

***- RegionId***

***- ResourceId***

***- ConsumedQuantity***

***- BilledCost***

***- EffectiveCost***

***- AwsUsageAccountId***

***- AwsServiceCode***

***- AwsUsageType***

***- AwsOperation***

***- AwsUnblendedRate***

***- AwsLineItemType***

***- NormalizationNote***



***AWS-specific source fields are retained for traceability.***



***## 4. Normalization Results***



***| Validation | Result |***

***|---|---:|***

***| Source records | 1,000,000 |***

***| Normalized records | 1,000,000 |***

***| Source total cost | 19,495,631.614647 |***

***| Normalized billed cost | 19,495,631.614647 |***

***| Record count match | Passed |***

***| Total cost match | Passed |***



***The source and normalized record counts and total billed costs match.***



***## 5. Automated Validation Tests***



***Nine automated tests were implemented in `src/test\_aws\_normalization.py`.***



***The tests cover:***



***1. Required columns exist.***

***2. Required columns contain no NULL values.***

***3. No duplicate normalized records.***

***4. Source and normalized record counts match.***

***5. Source and normalized costs match.***

***6. Cost values are valid.***

***7. Quantity values are valid.***

***8. Billing period dates are valid.***

***9. Charge category matches the source line item type.***



***\*\*Test result: All 9 tests passed.\*\****



***## 6. Additional Output Validation***



***### Account-wise distribution***



***Each of the five AWS accounts contains 200,000 records.***



***### Service-wise distribution***



***Each of the five AWS services contains 200,000 records.***



***### Region-wise distribution***



***| Region | Records |***

***|---|---:|***

***| ap-south-1 | 249,490 |***

***| eu-west-1 | 249,731 |***

***| us-east-1 | 250,838 |***

***| us-west-2 | 249,941 |***

***| \*\*Total\*\* | \*\*1,000,000\*\* |***



***### Cost consistency***



***- Total records checked: 1,000,000***

***- Matching BilledCost and EffectiveCost records: 1,000,000***

***- Mismatched records: 0***



***### Row-level source cost validation***



***- Source records compared: 1,000,000***

***- Matching source and normalized costs: 1,000,000***

***- Mismatched costs: 0***



***### Resource ID uniqueness***



***- Source records: 1,000,000***

***- Unique source ResourceIds: 1,000,000***

***- Normalized records: 1,000,000***

***- Unique normalized ResourceIds: 1,000,000***



***## 7. Limitations and Assumptions***



***- The dataset is synthetic and represents usage-based AWS billing records.***

***- The observed source data contains only the `Usage` line item type.***

***- `EffectiveCost` is mapped equal to `BilledCost` using `UnblendedCost` as a provisional assumption for this synthetic dataset. This does not establish production-level EffectiveCost accuracy.***

***- `ConsumedQuantity` is mapped from AWS `UsageAmount`, but the source dataset does not provide a corresponding unit.***

***- `AwsUsageAccountId` is retained as an AWS-specific field because its account hierarchy has not been confirmed.***

***- Some FOCUS fields, such as billing currency, billing account hierarchy, charge period, list cost, and contracted cost, are unavailable in the source dataset and have not been fabricated.***



***This is a provisional FOCUS-aligned staging implementation, not a claim of complete FOCUS 1.5 compliance.***



***## 8. Conclusion***



***AWS CUR normalization was implemented successfully and validated using nine automated tests and additional output checks. All 1,000,000 source records were normalized, with matching record counts and billed costs. Account, service, region, cost consistency, and ResourceId uniqueness checks also passed.***



***The normalized staging data is ready for further integration and analysis, subject to confirmation of the common schema and mapping assumptions by the project team.***

