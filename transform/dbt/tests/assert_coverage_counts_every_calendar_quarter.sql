-- The coverage the data health page publishes adds up to the fact table's calendar
-- quarters, tier by tier, so no bank-quarter is dropped from or counted twice in it.
with published as (

    select coalesce(metric_tier, 'none') as metric_tier, sum(bank_quarters) as bank_quarters
    from {{ ref('mart_data_quality') }}
    group by 1

),

facts as (

    select coalesce(metric_tier, 'none') as metric_tier, count(*) as bank_quarters
    from {{ ref('fct_bank_quarter') }}
    where month(quarter_end) in (3, 6, 9, 12) and quarter_end = last_day(quarter_end)
    group by 1

)

select *
from facts
full join published using (metric_tier)
where facts.bank_quarters is distinct from published.bank_quarters
