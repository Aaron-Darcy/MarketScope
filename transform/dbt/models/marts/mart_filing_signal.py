"""Every filing signal of specification 6.2 with the outcome of the quarter it falls in.

The events the result of `mart_filing_behaviour` rests on, so a reader can see which
filings were counted and what followed each. A Python model because the signals are defined
in the library the analysis uses (decision 0049).
"""

from typing import Any

import pandas as pd

from marketscope.filing_behaviour import read_inputs, signal_frame


# dbt passes its own context object and a DuckDB connection, neither of which is typed.
def model(dbt: Any, session: Any) -> pd.DataFrame:
    dbt.config(materialized="table")

    dbt.ref("int_filing_timeliness")
    dbt.ref("int_fact_revisions")
    dbt.ref("int_deposit_balances")
    dbt.ref("bank_entity_events")
    dbt.ref("dim_bank")

    return signal_frame(read_inputs(session))
