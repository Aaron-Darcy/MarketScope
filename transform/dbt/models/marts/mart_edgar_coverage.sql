-- The largest fifty US depository groups by FDIC data, each with whether and how EDGAR
-- reaches it, for the data health page.
--
-- Specification 4 publishes both counts of the gap there: the groups with no registered
-- securities and the foreign banking organisations. They come from the committed output of
-- the reference audit, which needs the FDIC to rerun and is rerun deliberately (decision
-- 0016), rather than from anything the warehouse loads.

{{ config(materialized='table') }}

select
    rank,
    mapped_name as institution,
    insured_deposits,
    reachability,
    case
        when reachability like 'covered%' then 'reachable'
        when reachability = 'absent_foreign_parent' then 'foreign_banking_organisation'
        else 'no_registered_securities'
    end as coverage,
    cast(cik as bigint) as cik,
    note
from {{ source('analysis', 'reference_audit') }}
