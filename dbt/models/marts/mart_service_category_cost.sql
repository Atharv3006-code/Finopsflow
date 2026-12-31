-- NULL cost policy:
-- Unknown costs remain NULL and are not converted to zero.
-- AWS UnblendedCost is reported separately from BilledCost.

select
    ProviderName,
    ServiceCategory,
    BillingCurrency,
    count(*) as TotalRecords,
    sum(BilledCost) as TotalBilledCost,
    sum(UnblendedCost) as TotalUnblendedCost,
    sum(EffectiveCost) as TotalEffectiveCost
from {{ ref('int_billing_union') }}
group by
    ProviderName,
    ServiceCategory,
    BillingCurrency
