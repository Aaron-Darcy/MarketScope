-- A report has a verdict or a reason it has none, never both and never neither, so a
-- report cannot drop out of the filing behaviour study without saying why.
select cik, report_type, period_end, verdict, unjudged_reason
from {{ ref('int_filing_timeliness') }}
where (verdict is null) = (unjudged_reason is null)
