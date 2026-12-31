-- Verify AWS staging preserves source row count and cost totals,
-- and does not invent charge dates or usage units.

with checks as (

    select 'AWS row count mismatch' as issue
    where
        (select count(*) from {{ ref('stg_aws_billing') }})
        <>
        (select count(*) from {{ source('finopsflow', 'aws_billing') }})

    union all

    select 'AWS BilledCost does not match UnblendedCost'
    where
        abs(
            (select sum(BilledCost) from {{ ref('stg_aws_billing') }})
            -
            (select sum(cast("lineItem/UnblendedCost" as double))
             from {{ source('finopsflow', 'aws_billing') }})
        ) > 0.000001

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
