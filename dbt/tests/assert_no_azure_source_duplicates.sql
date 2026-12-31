-- Fail if duplicate full records exist in Azure source.
select *
from {{ source('finopsflow', 'azure_billing') }}
group by all
having count(*) > 1
