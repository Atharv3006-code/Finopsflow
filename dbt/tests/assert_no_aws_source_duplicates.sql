-- Fail if duplicate full records exist in AWS source.
select *
from {{ source('finopsflow', 'aws_billing') }}
group by all
having count(*) > 1
