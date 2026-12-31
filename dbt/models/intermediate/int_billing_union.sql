-- Standardized 16-column multi-cloud billing union.
-- Source-specific unavailable fields remain NULL in staging models.

select
    BillingAccountId,
    SubAccountId,
    ProviderName,
    ServiceName,
    ResourceId,
    RegionName,
    BillingCurrency,
    BilledCost,
    EffectiveCost,
    UsageQuantity,
    UsageUnit,
    ChargePeriodStart,
    ChargePeriodEnd,
    ServiceCategory,
    ChargeCategory,
    ChargeClass
from {{ ref('stg_focus_billing') }}

union all

select
    BillingAccountId,
    SubAccountId,
    ProviderName,
    ServiceName,
    ResourceId,
    RegionName,
    BillingCurrency,
    BilledCost,
    EffectiveCost,
    UsageQuantity,
    UsageUnit,
    ChargePeriodStart,
    ChargePeriodEnd,
    ServiceCategory,
    ChargeCategory,
    ChargeClass
from {{ ref('stg_aws_billing') }}

union all

select
    BillingAccountId,
    SubAccountId,
    ProviderName,
    ServiceName,
    ResourceId,
    RegionName,
    BillingCurrency,
    BilledCost,
    EffectiveCost,
    UsageQuantity,
    UsageUnit,
    ChargePeriodStart,
    ChargePeriodEnd,
    ServiceCategory,
    ChargeCategory,
    ChargeClass
from {{ ref('stg_azure_billing') }}

union all

select
    BillingAccountId,
    SubAccountId,
    ProviderName,
    ServiceName,
    ResourceId,
    RegionName,
    BillingCurrency,
    BilledCost,
    EffectiveCost,
    UsageQuantity,
    UsageUnit,
    ChargePeriodStart,
    ChargePeriodEnd,
    ServiceCategory,
    ChargeCategory,
    ChargeClass
from {{ ref('stg_azure_generated_billing') }}
