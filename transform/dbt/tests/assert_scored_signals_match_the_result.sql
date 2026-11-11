-- Each single-signal sample counts the member-quarters its scored events fall in, so the
-- event table and the result the site states cannot disagree about what was counted.
with counted as (

    select signal, count(distinct (cik, quarter)) as quarters, count(distinct cik) as members
    from {{ ref('mart_filing_signal') }}
    where scored
    group by signal

)

select results.sample, results.signalled, counted.quarters, results.members_signalled, counted.members
from {{ ref('mart_filing_behaviour') }} as results
left join counted on counted.signal = results.sample
where results.sample <> 'any'
  and (counted.quarters is distinct from results.signalled
       or counted.members is distinct from results.members_signalled)
