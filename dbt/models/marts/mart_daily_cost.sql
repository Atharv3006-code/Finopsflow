select
    cast(ChargePeriodStart as date) as BillingDate,
    ProviderName,
    BillingCurrency,
    count(*) as TotalRecords,
    sum(BilledCost) as TotalBilledCost,
    sum(EffectiveCost) as TotalEffectiveCost
from {{ ref('int_billing_union') }}
where ChargePeriodStart is not null
group by
    cast(ChargePeriodStart as date),
    ProviderName,
    BillingCurrency
