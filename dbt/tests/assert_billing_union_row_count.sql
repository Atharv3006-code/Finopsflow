-- Verify that the union preserves the expected record count
-- for every provider across all four staging inputs.

with source_provider_counts as (

    select ProviderName, count(*) as record_count
    from {{ ref('stg_focus_billing') }}
    group by ProviderName

    union all

    select ProviderName, count(*) as record_count
    from {{ ref('stg_aws_billing') }}
    group by ProviderName

    union all

    select ProviderName, count(*) as record_count
    from {{ ref('stg_azure_billing') }}
    group by ProviderName

    union all

    select ProviderName, count(*) as record_count
    from {{ ref('stg_azure_generated_billing') }}
    group by ProviderName
),

expected as (
    select
        ProviderName,
        sum(record_count) as expected_count
    from source_provider_counts
    group by ProviderName
),

actual as (
    select
        ProviderName,
        count(*) as actual_count
    from {{ ref('int_billing_union') }}
    group by ProviderName
)

select
    coalesce(e.ProviderName, a.ProviderName) as ProviderName,
    coalesce(e.expected_count, 0) as expected_count,
    coalesce(a.actual_count, 0) as actual_count
from expected e
full outer join actual a
    on e.ProviderName is not distinct from a.ProviderName
where
    coalesce(e.expected_count, 0)
    <> coalesce(a.actual_count, 0)
