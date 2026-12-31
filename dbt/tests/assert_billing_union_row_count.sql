-- Verify the union preserves all records from its four staging inputs.

select
    'Union row count mismatch' as issue
where
    (select count(*) from {{ ref('int_billing_union') }})
    <>
    (
        (select count(*) from {{ ref('stg_focus_billing') }})
        +
        (select count(*) from {{ ref('stg_aws_billing') }})
        +
        (select count(*) from {{ ref('stg_azure_billing') }})
        +
        (select count(*) from {{ ref('stg_azure_generated_billing') }})
    )
