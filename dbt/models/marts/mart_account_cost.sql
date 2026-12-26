select
    BillingAccountId,
    SubAccountId,
    ProviderName,
    BillingCurrency,
    count(*) as TotalRecords,
    sum(BilledCost) as TotalBilledCost,
    sum(EffectiveCost) as TotalEffectiveCost
from {{ ref('int_billing_union') }}
group by
    BillingAccountId,
    SubAccountId,
    ProviderName,
    BillingCurrency
