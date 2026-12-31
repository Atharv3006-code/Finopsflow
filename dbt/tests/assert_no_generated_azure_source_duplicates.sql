-- Fail if duplicate full records exist in generated Azure source.
select *
from {{ source('finopsflow', 'azure_generated_billing') }}
group by all
having count(*) > 1
