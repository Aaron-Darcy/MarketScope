"""The pre-registered filing behaviour result and each signal alone, one row per sample.

A Python model so the site states the result the filing behaviour analysis reports,
computed by the same functions on the same seed (decision 0049), as the persistence result
is (decision 0043).
"""

from typing import Any

import pandas as pd

from marketscope.filing_behaviour import read_inputs, result_frame


# dbt passes its own context object and a DuckDB connection, neither of which is typed.
def model(dbt: Any, session: Any) -> pd.DataFrame:
    dbt.config(materialized="table")

    # read_inputs queries these models by name on the session. Referencing them declares the
    # dependency, so dbt builds this model after them.
    dbt.ref("int_filing_timeliness")
    dbt.ref("int_fact_revisions")
    dbt.ref("int_deposit_balances")
    dbt.ref("bank_entity_events")
    dbt.ref("dim_bank")

    return result_frame(read_inputs(session))
