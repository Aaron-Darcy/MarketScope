-- One row per periodic report, amendment of one, or notice that one will be late, filed by a
-- universe member.
--
-- The submissions endpoint lists every form a filer has made, from prospectus supplements to
-- ownership reports; the filing behaviour study reads only the reports that carry the
-- financial statements and the filings that change or delay them. A 10-K405, the annual
-- report form used until 2003 where an insider had filed late, is an annual report. A
-- transition report, filed after a change of fiscal year, covers a period of a different
-- length from the reports around it and is kept but marked.
--
-- report_date is the period the filing covers as EDGAR records it. For an amendment or a
-- late notice it is the period of the report amended or delayed, which is how the two are
-- matched to the original downstream.

with filings as (

    select
        cik,
        accession_number,
        form,
        filing_date,
        report_date,
        acceptance_datetime,
        is_xbrl
    from {{ source('raw', 'sec_filings') }}
    where cik in (select cik from {{ source('raw', 'universe') }})
      and form in (
          '10-K', '10-K/A', '10-K405', '10-K405/A', '10-KT', '10-KT/A',
          '10-Q', '10-Q/A', '10-QT', '10-QT/A',
          'NT 10-K', 'NT 10-K/A', 'NT 10-Q', 'NT 10-Q/A'
      )

)

select
    cik,
    accession_number,
    form,
    case
        when form like '%10-K%' then '10-K'
        else '10-Q'
    end as report_type,
    case
        when form like 'NT %' then 'late_notice'
        when form like '%/A' then 'amendment'
        else 'original'
    end as filing_role,
    form in ('10-KT', '10-KT/A', '10-QT', '10-QT/A') as is_transition_report,
    report_date,
    filing_date,
    date_diff('day', report_date, filing_date) as days_after_period,
    try_cast(acceptance_datetime as timestamptz) as accepted_at,
    is_xbrl
from filings
