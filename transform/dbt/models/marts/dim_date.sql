-- One row per calendar quarter the panel covers, from the first XBRL filings to the last
-- quarter any member has reported.
--
-- The panel is quarterly and every fact, beta and filing signal is keyed on a calendar
-- quarter end, so the date dimension is at that grain rather than daily. Each quarter
-- carries the study cycle it falls in, so coverage can be read by cycle as well as by year.

{{ config(materialized='table') }}

with bounds as (

    select
        min(quarter_end) as first_quarter,
        max(quarter_end) as last_quarter
    from {{ ref('fct_bank_quarter') }}

),

quarters as (

    select cast(last_day(month_start + interval 2 month) as date) as quarter_end
    from bounds,
        range(
            date_trunc('quarter', first_quarter),
            last_quarter + interval 1 day,
            interval 3 month
        ) as months(month_start)

)

select
    quarters.quarter_end,
    year(quarters.quarter_end) as calendar_year,
    quarter(quarters.quarter_end) as calendar_quarter,
    year(quarters.quarter_end) || 'Q' || quarter(quarters.quarter_end) as quarter_label,
    cycles.cycle_name,
    rates.rate_fraction as policy_rate_fraction
from quarters
left join {{ ref('dim_rate_cycle') }} as cycles
  on cycles.cycle_name is not null
 and quarters.quarter_end between cycles.start_quarter and cycles.end_quarter
left join {{ ref('int_rate_cycles') }} as rates
  on rates.quarter_end = quarters.quarter_end
