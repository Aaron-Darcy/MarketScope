-- The date dimension has no gaps: every calendar quarter end a bank-quarter falls on is in
-- it, and the dimension runs one quarter after another from first to last. Discover's and
-- Goldman Sachs's fiscal quarters that end off the calendar quarter are not calendar
-- quarters and are not expected.
select 'missing' as problem, facts.quarter_end
from (
    select distinct quarter_end
    from {{ ref('fct_bank_quarter') }}
    where month(quarter_end) in (3, 6, 9, 12) and quarter_end = last_day(quarter_end)
) as facts
left join {{ ref('dim_date') }} as dates using (quarter_end)
where dates.quarter_end is null

union all

select 'gap' as problem, quarter_end
from (
    select
        quarter_end,
        lead(quarter_end) over (order by quarter_end) as next_quarter
    from {{ ref('dim_date') }}
)
where next_quarter is not null
  and next_quarter <> last_day(quarter_end + interval 1 day + interval 2 month)
