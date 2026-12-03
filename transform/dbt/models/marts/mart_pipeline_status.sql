-- One row per raw source: when it was last loaded, how many rows it holds, and the span of
-- data it covers, for the data health page.
--
-- Each source is dated by its data, as its freshness check is, and the lag is measured from
-- the newest data to the load rather than to today: the site is built from a committed
-- export, so a lag measured to the reader's day would describe the export's age, not the
-- pipeline's.

{{ config(materialized='table') }}

with loads as (

    select source, loaded_at, rows
    from {{ source('raw', 'ingest_log') }}

),

spans as (

    select 'sec_facts' as source, min(filed) as first_data, max(filed) as latest_data
    from {{ source('raw', 'sec_facts') }}

    union all

    select 'sec_filings', min(filing_date), max(filing_date)
    from {{ source('raw', 'sec_filings') }}

    union all

    select 'fred_observations', min(observation_date), max(observation_date)
    from {{ source('raw', 'fred_observations') }}
    where series_id = 'FEDFUNDS' and value is not null

    union all

    select 'fdic_financials', min(report_date), max(report_date)
    from {{ source('raw', 'fdic_financials') }}

    union all

    select 'ffiec_call_items', min(report_date), max(report_date)
    from {{ source('raw', 'ffiec_call_items') }}

)

select
    loads.source,
    case loads.source
        when 'sec_facts' then 'SEC XBRL company facts'
        when 'sec_filings' then 'SEC filing index'
        when 'sec_registrants' then 'SEC registrant metadata'
        when 'fred_observations' then 'FRED federal funds and Treasury rates'
        when 'fdic_financials' then 'FDIC BankFind Call Report figures'
        when 'ffiec_call_items' then 'FFIEC Call Report averages and balances'
        when 'universe' then 'Committed universe seed'
    end as description,
    cast(loads.loaded_at as date) as loaded_on,
    loads.rows,
    spans.first_data,
    spans.latest_data,
    date_diff('day', spans.latest_data, cast(loads.loaded_at as date)) as lag_at_load_days
from loads
left join spans using (source)
