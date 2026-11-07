-- Amendments and notices attach to their report rather than standing beside it, so each
-- filer files one report of each type for a period.
select cik, report_type, period_end, count(*) as reports
from {{ ref('int_filing_timeliness') }}
group by cik, report_type, period_end
having count(*) > 1
