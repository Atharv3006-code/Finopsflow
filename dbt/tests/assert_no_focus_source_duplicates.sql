-- Fail if duplicate full records exist in FOCUS source.
select *
from {{ source('finopsflow', 'focus_billing') }}
group by all
having count(*) > 1
