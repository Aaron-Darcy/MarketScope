-- One row per periodic report a member filed, or announced late and never filed: the
-- filing history on each bank's page and the timeliness figures of the filing behaviour
-- case study.
--
-- The verdict and its inputs come from int_filing_timeliness, which judges each report
-- through the library the analysis uses (decision 0048). Joined to the member dimension
-- only for the exit, so a page can say a report was the filer's last.

with reports as (

    select * from {{ ref('int_filing_timeliness') }}

),

members as (

    select cik, last_filed_period, exit_type
    from {{ ref('dim_bank') }}

)

select
    reports.cik,
    reports.report_type,
    reports.period_end,
    reports.accession_number,
    reports.filing_date,
    reports.days_after_period,
    reports.filer_category,
    reports.deadline,
    reports.verdict,
    reports.days_past_deadline,
    reports.category_sensitive,
    reports.notice_accession,
    reports.notice_filing_date,
    reports.notice_in_time,
    reports.amendments,
    reports.first_amendment_date,
    reports.unjudged_reason,
    reports.period_end = members.last_filed_period as is_last_report
from reports
join members using (cik)
