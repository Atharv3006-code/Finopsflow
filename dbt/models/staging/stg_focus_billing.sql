select
    cast(BillingAccountId as varchar) as BillingAccountId,
    cast(SubAccountId as varchar) as SubAccountId,
    ProviderName,
    ServiceName,
    ResourceId,
    RegionName,
    BillingCurrency,
    BilledCost,
    EffectiveCost,
    ConsumedQuantity as UsageQuantity,
    ConsumedUnit as UsageUnit,
    cast(ChargePeriodStart as timestamp) as ChargePeriodStart,
    cast(ChargePeriodEnd as timestamp) as ChargePeriodEnd,
    ServiceCategory,
    ChargeCategory,
    ChargeClass
from {{ source('finopsflow', 'focus_billing') }}
