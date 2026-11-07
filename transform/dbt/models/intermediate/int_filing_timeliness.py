"""Every periodic report a member filed, judged against its statutory deadline.

The deadline rules and the matching of notices and amendments to their report live in the
`marketscope` library (decision 0048), so the warehouse and the filing behaviour analysis
judge a filing the same way.
"""

from typing import Any

import pandas as pd

from marketscope.filing_deadlines import FloatReport
from marketscope.filing_record import Filing, filing_record


# dbt passes its own context object and a DuckDB connection, neither of which is typed.
def model(dbt: Any, session: Any) -> pd.DataFrame:
    dbt.config(materialized="table")

    filings = [
        Filing(*row)
        for row in dbt.ref("stg_sec__filings")
        .project(
            "cik, accession_number, report_type, filing_role, is_transition_report, "
            "report_date, filing_date"
        )
        .fetchall()
    ]

    # A 10-K's float is read from the 10-K itself, latest filing first: 10-Qs and 8-Ks
    # repeat floats with stray zeros.
    floats: dict[int, list[FloatReport]] = {}
    for cik, measured_on, value in (
        dbt.ref("stg_sec__company_facts")
        .filter("taxonomy = 'dei' and tag = 'EntityPublicFloat' and form = '10-K'")
        .aggregate("cik, period_end, arg_max(value, filed)")
        .fetchall()
    ):
        floats.setdefault(cik, []).append(FloatReport(measured_on, value))

    return filing_record(filings, floats)
