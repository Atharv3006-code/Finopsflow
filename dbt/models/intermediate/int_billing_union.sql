-- Azure source overlap validation:
-- Both datasets contain 1,000,000 rows.
-- Normalized exact row comparison returned zero matches.
-- Normalized billing-key comparison also returned zero matches.
-- Retain both sources while preserving separate staging models.

select * from {{ ref('stg_focus_billing') }}

union all

select * from {{ ref('stg_aws_billing') }}

union all

select * from {{ ref('stg_azure_billing') }}

union all

select * from {{ ref('stg_azure_generated_billing') }}
