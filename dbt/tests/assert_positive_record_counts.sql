select 'mart_daily_cost' as model_name, TotalRecords
from {{ ref('mart_daily_cost') }}
where TotalRecords <= 0

union all

select 'mart_account_cost' as model_name, TotalRecords
from {{ ref('mart_account_cost') }}
where TotalRecords <= 0

union all

select 'mart_service_category_cost' as model_name, TotalRecords
from {{ ref('mart_service_category_cost') }}
where TotalRecords <= 0
