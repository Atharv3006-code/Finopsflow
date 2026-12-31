-- Fail if normalized full records overlap between Azure datasets.
-- DATE and TIMESTAMP values are normalized to TIMESTAMP.

select
    BillingAccountId,
    SubAccountId,
    ProviderName,
    ServiceName,
    ResourceId,
    Region,
    UsageQuantity,
    UsageUnit,
    BillingCurrency,
    BilledCost,
    cast(ChargePeriodStart as timestamp) as ChargePeriodStart,
    cast(ChargePeriodEnd as timestamp) as ChargePeriodEnd
from {{ source('finopsflow', 'azure_billing') }}

intersect

select
    BillingAccountId,
    SubAccountId,
    ProviderName,
    ServiceName,
    ResourceId,
    Region,
    UsageQuantity,
    UsageUnit,
    BillingCurrency,
    BilledCost,
    cast(ChargePeriodStart as timestamp) as ChargePeriodStart,
    cast(ChargePeriodEnd as timestamp) as ChargePeriodEnd
from {{ source('finopsflow', 'azure_generated_billing') }}
