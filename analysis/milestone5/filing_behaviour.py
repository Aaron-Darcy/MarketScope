"""Milestone 5: does filing behaviour carry early-warning information about deposit outflows?

Implements specification 6.2 as pre-registered in decision 0049, before any outcome had
been computed. The signals, the outcome, the statistic, the test, the interval and the seed
are fixed there and read from `marketscope.filing_behaviour`. A departure from them has to
be recorded as a new decision before its result is reported.

Usage:
    python analysis/milestone5/filing_behaviour.py
"""

from __future__ import annotations

import argparse
import logging
import sys
from datetime import date
from pathlib import Path

import pandas as pd

from marketscope import store
from marketscope.filing_behaviour import (
    FAILED,
    PERMUTATIONS,
    RESAMPLES,
    SEED,
    Inputs,
    Result,
    Signal,
    assess,
    excess_delays,
    observations,
    quarter_end,
    read_inputs,
)
from marketscope.ranking import spearman
from marketscope.store import DATABASE_PATH

logger = logging.getLogger(__name__)

OUTPUT_DIR = Path(__file__).parent / "output"

SIGNAL_NAMES = {
    Signal.TIMELINESS: "T  deadline breached or report never filed",
    Signal.AMENDMENT: "A  report amended",
    Signal.RESTATEMENT: "R  headline figure restated by 1% or more",
    Signal.DELAY: "D  filed a week or more beyond the filer's median",
}


def describe(result: Result) -> list[str]:
    return [
        f"  member-quarters {result.member_quarters:,}, signalled {result.signalled} "
        f"at {result.members_signalled} members",
        f"  P(signalled fares worse): {result.statistic:.3f}",
        f"  one-sided permutation p ({PERMUTATIONS:,} permutations within quarters): "
        f"{result.p_value:.4f}",
        f"  95% interval, members resampled ({RESAMPLES:,} resamples, "
        f"{result.interval.undefined} undefined): "
        f"{result.interval.low:.3f} to {result.interval.high:.3f}",
    ]


def delay_correlation(inputs: Inputs, outcome: dict[tuple[int, date], float]) -> str:
    pairs = [
        (delay.excess_days, outcome[(delay.cik, quarter_end(delay.filing_date))])
        for delay in excess_delays(inputs.reports)
        if (delay.cik, quarter_end(delay.filing_date)) in outcome
    ]
    if len(pairs) < 2:
        return "Excess days against excess deposit growth: too few reports"
    rho = spearman([days for days, _ in pairs], [growth for _, growth in pairs])
    return (
        "Excess days against excess deposit growth, every report with four earlier to "
        f"judge by: Spearman {rho:+.3f} across {len(pairs):,} reports "
        "(a negative value would mean later filing preceded weaker growth)"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, default=DATABASE_PATH)
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_DIR)
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    connection = store.connect(args.database, read_only=True)
    try:
        inputs = read_inputs(connection)
        names = dict(connection.execute("select cik, registrant_name from dim_bank").fetchall())
    finally:
        connection.close()

    events = inputs.events()
    outcome = inputs.outcomes()
    sample = observations(outcome, events)
    primary = assess("any signal", sample)

    lines = [
        "Filing behaviour and subsequent deposit growth, as pre-registered in specification 6.2",
        "",
        f"Window: member-quarters from {min(q for _, q in outcome)} to "
        f"{max(q for _, q in outcome)}, outcome to {inputs.last_quarter}",
        f"Failures inside a window, ranked worst: "
        f"{sum(1 for value in outcome.values() if value == FAILED)}",
        "",
        "Primary: any of the four signals",
        *describe(primary),
        f"  seed {SEED}",
        "",
        "Filing behaviour carries early-warning information: "
        + (
            "shown. The statistic is above 0.5 with p below 0.05."
            if primary.shown
            else "not shown. The statistic does not clear the pre-registered bar."
        ),
        "",
        "Secondary, each signal alone, reported without a claim of its own:",
    ]
    for signal, name in SIGNAL_NAMES.items():
        lines.append(name)
        lines.extend(
            describe(assess(signal.value, observations(outcome, events, frozenset({signal}))))
        )
    lines += ["", delay_correlation(inputs, outcome)]

    rows = []
    for event in events:
        quarter = quarter_end(event.dated)
        rows.append(
            {
                "registrant_name": names[event.cik],
                "signal": event.signal.value,
                "dated": event.dated,
                "detail": event.detail,
                "quarter": quarter,
                "excess_deposit_growth": outcome.get((event.cik, quarter)),
            }
        )
    table = pd.DataFrame(rows)

    args.output_dir.mkdir(parents=True, exist_ok=True)
    table.to_csv(args.output_dir / "filing_behaviour_events.csv", index=False)
    report = "\n".join(lines)
    print(report)
    (args.output_dir / "filing_behaviour.txt").write_text(report + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
