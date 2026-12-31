-- AWS CUR staging model.
-- UnblendedCost is preserved as an AWS-specific cost measure.
-- It is not assumed to be equivalent to FOCUS BilledCost.

select
    cast(null as varchar) as BillingAccountId,
    cast("lineItem/UsageAccountId" as varchar) as SubAccountId,
    'AWS' as ProviderName,
    cast("lineItem/ProductCode" as varchar) as ServiceName,
    cast("lineItem/ResourceId" as varchar) as ResourceId,
    cast("product/region" as varchar) as RegionName,
    cast(null as varchar) as BillingCurrency,
    cast(null as double) as BilledCost,
    cast("lineItem/UnblendedCost" as double) as UnblendedCost,
    cast(null as double) as EffectiveCost,
    cast("lineItem/UsageAmount" as double) as UsageQuantity,
    cast(null as varchar) as UsageUnit,
    cast(null as timestamp) as ChargePeriodStart,
    cast(null as timestamp) as ChargePeriodEnd,
    cast(null as varchar) as ServiceCategory,
    cast("lineItem/LineItemType" as varchar) as ChargeCategory,
    cast(null as varchar) as ChargeClass
from {{ source('finopsflow', 'aws_billing') }}
