-- Bank-quarters by comparability tier and calendar year, for the coverage chart on the data
-- health page that specification 3.1 asks for.
--
-- A row of the fact table with a balance and no cost of deposits has no tier; it is counted
-- as `none`, so the counts add to the fact table and a reader sees how much of the panel
-- resolves no cost at all rather than only the tiers that do.

{{ config(materialized='table') }}

with quarters as (

    select
        facts.cik,
        facts.quarter_end,
        coalesce(facts.metric_tier, 'none') as metric_tier,
        dates.calendar_year
    from {{ ref('fct_bank_quarter') }} as facts
    join {{ ref('dim_date') }} as dates using (quarter_end)

)

select
    calendar_year,
    metric_tier,
    count(*) as bank_quarters,
    count(distinct cik) as banks
from quarters
group by calendar_year, metric_tier
