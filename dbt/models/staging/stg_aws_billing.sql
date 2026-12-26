select
    cast(null as varchar) as BillingAccountId,
    cast("lineItem/UsageAccountId" as varchar) as SubAccountId,
    'AWS' as ProviderName,
    "lineItem/ProductCode" as ServiceName,
    "lineItem/ResourceId" as ResourceId,
    "product/region" as RegionName,
    cast(null as varchar) as BillingCurrency,
    "lineItem/UnblendedCost" as BilledCost,
    "lineItem/UnblendedCost" as EffectiveCost,
    "lineItem/UsageAmount" as UsageQuantity,
    cast(null as varchar) as UsageUnit,
    cast("bill/BillingPeriodStartDate" as timestamp) as ChargePeriodStart,
    cast("bill/BillingPeriodEndDate" as timestamp) as ChargePeriodEnd,
    "product/servicecode" as ServiceCategory,
    "lineItem/LineItemType" as ChargeCategory,
    cast(null as varchar) as ChargeClass
from {{ source('finopsflow', 'aws_billing') }}
