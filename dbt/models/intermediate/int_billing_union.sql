select * from {{ ref('stg_focus_billing') }}

union all

select * from {{ ref('stg_aws_billing') }}

union all

select * from {{ ref('stg_azure_billing') }}

union all

select * from {{ ref('stg_azure_generated_billing') }}
