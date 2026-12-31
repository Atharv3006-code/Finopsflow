select
    cast(BillingAccountId as varchar) as BillingAccountId,
    cast(SubAccountId as varchar) as SubAccountId,
    ProviderName,
    ServiceName,
    ResourceId,
    Region as RegionName,
    BillingCurrency,
    BilledCost,
    cast(null as double) as UnblendedCost,
    cast(null as double) as EffectiveCost,
    UsageQuantity,
    UsageUnit,
    cast(ChargePeriodStart as timestamp) as ChargePeriodStart,
    cast(ChargePeriodEnd as timestamp) as ChargePeriodEnd,
    cast(null as varchar) as ServiceCategory,
    cast(null as varchar) as ChargeCategory,
    cast(null as varchar) as ChargeClass
from {{ source('finopsflow', 'azure_generated_billing') }}
