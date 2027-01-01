-- Verify AWS staging preserves source row count and cost totals.
-- AWS BilledCost and EffectiveCost are intentionally NULL.
-- UnblendedCost is preserved as a separate AWS-specific measure.

with source_totals as (
    select
        count(*) as source_row_count,
        sum(try_cast("lineItem/UnblendedCost" as double))
            as source_unblended_cost
    from {{ source('finopsflow', 'aws_billing') }}
),

staging_totals as (
    select
        count(*) as staging_row_count,
        sum(UnblendedCost) as staging_unblended_cost,
        count(*) filter (where BilledCost is not null)
            as billed_cost_nonnull,
        count(*) filter (where EffectiveCost is not null)
            as effective_cost_nonnull
    from {{ ref('stg_aws_billing') }}
),

checks as (

    select 'AWS row count mismatch' as issue
    from source_totals, staging_totals
    where source_row_count <> staging_row_count

    union all

    select 'AWS BilledCost must remain NULL'
    from staging_totals
    where billed_cost_nonnull > 0

    union all

    select 'AWS EffectiveCost must remain NULL'
    from staging_totals
    where effective_cost_nonnull > 0

    union all

    select 'AWS UnblendedCost does not match source total'
    from source_totals, staging_totals
    where
        (
            source_unblended_cost is null
            and staging_unblended_cost is not null
        )
        or (
            source_unblended_cost is not null
            and staging_unblended_cost is null
        )
        or (
            source_unblended_cost is not null
            and staging_unblended_cost is not null
            and abs(
                source_unblended_cost - staging_unblended_cost
            ) > 0.000001
        )

    union all

    select 'AWS charge dates or UsageUnit were populated without source support'
    where exists (
        select 1
        from {{ ref('stg_aws_billing') }}
        where ChargePeriodStart is not null
           or ChargePeriodEnd is not null
           or UsageUnit is not null
    )
)

select * from checks
