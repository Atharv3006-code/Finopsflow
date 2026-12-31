-- AWS CUR staging model.
-- Billing-period dates are intentionally not mapped to charge-period dates.
-- UsageType is not treated as a standardized UsageUnit.
-- UnblendedCost is retained as the available AWS line-item cost measure.
-- EffectiveCost and BillingCurrency remain NULL because no supported
-- equivalent fields are present in this source.

select
    cast(null as varchar) as BillingAccountId,
    cast("lineItem/UsageAccountId" as varchar) as SubAccountId,
    'AWS' as ProviderName,
    cast("lineItem/ProductCode" as varchar) as ServiceName,
    cast("lineItem/ResourceId" as varchar) as ResourceId,
    cast("product/region" as varchar) as RegionName,
    cast(null as varchar) as BillingCurrency,
    cast("lineItem/UnblendedCost" as double) as BilledCost,
    cast(null as double) as EffectiveCost,
    cast("lineItem/UsageAmount" as double) as UsageQuantity,
    cast(null as varchar) as UsageUnit,
    cast(null as timestamp) as ChargePeriodStart,
    cast(null as timestamp) as ChargePeriodEnd,
    cast(null as varchar) as ServiceCategory,
    cast("lineItem/LineItemType" as varchar) as ChargeCategory,
    cast(null as varchar) as ChargeClass
from {{ source('finopsflow', 'aws_billing') }}
