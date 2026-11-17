select calendar_year, metric_tier, count(*) as rows
from {{ ref('mart_data_quality') }}
group by calendar_year, metric_tier
having count(*) > 1
