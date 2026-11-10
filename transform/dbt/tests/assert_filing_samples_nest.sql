-- Every sample is drawn from the same member-quarters, and a quarter signalled by any one
-- signal is signalled in the primary sample, so the primary count lies between the largest
-- single signal and the sum of them.
with results as (

    select * from {{ ref('mart_filing_behaviour') }}

),

primary_sample as (

    select member_quarters, signalled from results where sample = 'any'

),

singles as (

    select
        min(member_quarters) as fewest,
        max(member_quarters) as most,
        max(signalled) as largest,
        sum(signalled) as total
    from results
    where sample <> 'any'

)

select *
from primary_sample, singles
where fewest <> member_quarters
   or most <> member_quarters
   or signalled < largest
   or signalled > total
