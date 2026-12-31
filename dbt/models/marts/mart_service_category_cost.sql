-- NULL cost policy:
-- SUM ignores individual NULL cost values.
-- If every cost in a group is NULL, the aggregate remains NULL.
-- Missing costs are not converted to zero because zero and unknown
-- represent different financial meanings.

select
    ProviderName,
    ServiceCategory,
    BillingCurrency,
    count(*) as TotalRecords,
    sum(BilledCost) as TotalBilledCost,
    sum(EffectiveCost) as TotalEffectiveCost
from {{ ref('int_billing_union') }}
group by
    ProviderName,
    ServiceCategory,
    BillingCurrency
