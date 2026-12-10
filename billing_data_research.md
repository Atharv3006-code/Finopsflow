# FinOpsFlow – Billing Data Research

## 1. Dataset Overview
- Dataset name: FOCUS Billing Dataset
- Total records: 100,000
- Total columns: 44
- Billing currency: USD
- Main billing period: September 2024

## 2. Cloud Providers
The dataset contains four cloud providers:
- AWS – 94,351 records
- Microsoft – 4,964 records
- Oracle – 683 records
- Google Cloud – 2 records

## 3. Important FOCUS Billing Fields

| Field | Description |
|---|---|
| ProviderName | Cloud provider |
| BilledCost | Billed amount |
| EffectiveCost | Effective resource cost |
| ListCost | Cost based on list pricing |
| BillingCurrency | Billing currency |
| ChargeCategory | Type of billing charge |
| ServiceName | Cloud service name |
| ServiceCategory | Service classification |
| ConsumedQuantity | Amount of resource consumed |
| ConsumedUnit | Consumption measurement unit |
| RegionName | Cloud resource region |
| ResourceId | Resource identifier |
| Tags | Resource metadata |

## 4. Data Quality Observations
- Some columns contain missing values.
- ChargeClass is completely empty.
- ResourceName has many missing values.
- Tags contains JSON-formatted data.
- ProviderName contains multiple cloud providers.

## 5. Conclusion
The dataset follows a common cloud billing structure and contains cost, usage, resource, pricing and provider information. These fields can be used for cloud cost analysis and multi-cloud cost management in FinOpsFlow.