"""The filing behaviour analysis as pre-registered in specification 6.2 and decision 0049.

Every constant and rule here was fixed before any outcome was computed. Signals are dated by
the filing that makes them public, and the outcome is measured from the quarter end before
that date, so nothing a reader could not have known at the time enters a signal.
"""

from __future__ import annotations

import math
import random
import statistics
from collections import defaultdict
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from enum import StrEnum

import duckdb
import pandas as pd

from marketscope.ranking import Interval, average_ranks, quantile

SEED = 20261108
PERMUTATIONS = 10_000
RESAMPLES = 2_000
SIGNIFICANCE = 0.05

FIRST_QUARTER = date(2009, 9, 30)
HORIZON_QUARTERS = 4

# The last quarter end the warehouse held when the plan was fixed. Outcome windows close no
# later than this, so a later load adds events after it, unscored, rather than recomputing a
# result the plan says is computed once (decision 0057).
OUTCOMES_TO = date(2026, 6, 30)

RESTATEMENT_SHARE = 0.01
RESTATEMENT_TAGS = frozenset({"NetIncomeLoss", "Assets", "StockholdersEquity", "Deposits"})
RESTATEMENT_FORMS = frozenset({"10-K", "10-Q"})

DELAY_DAYS = 7
DELAY_HISTORY = 8
DELAY_MIN_HISTORY = 4

BREACH_VERDICTS = frozenset({"within_extension", "late", "not_filed"})

# A failed member has no balance at the end of its window. It is ranked below every member
# that survived, which a log change cannot express.
FAILED = -math.inf


class Signal(StrEnum):
    TIMELINESS = "T"
    AMENDMENT = "A"
    RESTATEMENT = "R"
    DELAY = "D"


@dataclass(frozen=True)
class Event:
    cik: int
    signal: Signal
    dated: date
    detail: str


def quarter_end(day: date) -> date:
    month = (day.month - 1) // 3 * 3 + 3
    following = date(day.year + (month == 12), month % 12 + 1, 1)
    return following - timedelta(days=1)


def shift_quarters(end: date, quarters: int) -> date:
    """The calendar quarter end a number of quarters from another."""
    index = end.year * 4 + (end.month - 1) // 3 + quarters
    year, position = divmod(index, 4)
    return quarter_end(date(year, position * 3 + 1, 1))


@dataclass(frozen=True)
class Report:
    cik: int
    report_type: str
    period_end: date
    filing_date: date | None
    verdict: str | None
    notice_filing_date: date | None
    amendments: int
    first_amendment_date: date | None


@dataclass(frozen=True)
class Revision:
    cik: int
    tag: str
    previous_value: float
    revised_value: float
    revised_accession: str
    revised_filed: date
    revised_form: str


def timeliness_events(reports: Iterable[Report]) -> list[Event]:
    events = []
    for report in reports:
        if report.verdict not in BREACH_VERDICTS:
            continue
        dated = report.notice_filing_date or report.filing_date
        if dated is None:
            raise ValueError(f"a {report.verdict} report has neither a notice nor a filing date")
        events.append(Event(report.cik, Signal.TIMELINESS, dated, report.verdict))
    return events


def amendment_events(reports: Iterable[Report]) -> list[Event]:
    return [
        Event(
            report.cik,
            Signal.AMENDMENT,
            report.first_amendment_date,
            f"{report.report_type} for {report.period_end}",
        )
        for report in reports
        if report.amendments > 0 and report.first_amendment_date is not None
    ]


def restatement_events(revisions: Iterable[Revision]) -> list[Event]:
    """One event per filing that moves a published headline figure by the threshold or more."""
    filings: dict[tuple[int, str], tuple[date, set[str]]] = {}
    for revision in revisions:
        if revision.tag not in RESTATEMENT_TAGS or revision.revised_form not in RESTATEMENT_FORMS:
            continue
        if revision.previous_value == 0:
            continue
        share = abs(revision.revised_value - revision.previous_value) / abs(revision.previous_value)
        if share < RESTATEMENT_SHARE:
            continue
        key = (revision.cik, revision.revised_accession)
        filings.setdefault(key, (revision.revised_filed, set()))[1].add(revision.tag)
    return [
        Event(cik, Signal.RESTATEMENT, filed, ", ".join(sorted(tags)))
        for (cik, _), (filed, tags) in sorted(filings.items())
    ]


@dataclass(frozen=True)
class Delay:
    cik: int
    report_type: str
    period_end: date
    filing_date: date
    excess_days: float


def excess_delays(reports: Iterable[Report]) -> list[Delay]:
    """Days each report was filed beyond the median of the filer's previous eight of its type.

    A report with fewer than four earlier reports of its type to judge by has no excess.
    """
    history: dict[tuple[int, str], list[tuple[date, date]]] = defaultdict(list)
    for report in reports:
        if report.filing_date is not None:
            history[(report.cik, report.report_type)].append(
                (report.period_end, report.filing_date)
            )

    delays = []
    for (cik, report_type), own in sorted(history.items()):
        own.sort()
        lags = [(filed - period).days for period, filed in own]
        for position, (period, filed) in enumerate(own):
            earlier = lags[max(0, position - DELAY_HISTORY) : position]
            if len(earlier) < DELAY_MIN_HISTORY:
                continue
            excess = lags[position] - statistics.median(earlier)
            delays.append(Delay(cik, report_type, period, filed, excess))
    return delays


def delay_events(reports: Iterable[Report]) -> list[Event]:
    """Reports filed a week or more beyond the median of the filer's previous eight of their type."""
    return [
        Event(d.cik, Signal.DELAY, d.filing_date, f"{d.report_type} for {d.period_end}")
        for d in excess_delays(reports)
        if d.excess_days >= DELAY_DAYS
    ]


def outcomes(
    deposits: dict[tuple[int, date], float],
    material_quarters: set[tuple[int, date]],
    failures: dict[int, date],
    last_quarter: date,
) -> dict[tuple[int, date], float]:
    """Excess deposit growth over the window starting before each member-quarter.

    The window runs from the quarter end before the quarter to the fourth quarter end after
    it. Growth is the change in log total deposits less the median across members with both
    balances. A material entity event inside the window excludes it, and a failure inside
    it scores `FAILED`.
    """
    members = sorted({cik for cik, _ in deposits} | set(failures))
    raw: dict[tuple[int, date], float] = {}
    quarter = FIRST_QUARTER
    while shift_quarters(quarter, HORIZON_QUARTERS - 1) <= last_quarter:
        base = shift_quarters(quarter, -1)
        horizon = shift_quarters(quarter, HORIZON_QUARTERS - 1)
        window = [shift_quarters(base, step) for step in range(1, HORIZON_QUARTERS + 1)]
        for cik in members:
            if any((cik, q) in material_quarters for q in window):
                continue
            failed = failures.get(cik)
            start = deposits.get((cik, base))
            if failed is not None and base < failed <= horizon and start:
                raw[(cik, quarter)] = FAILED
                continue
            end = deposits.get((cik, horizon))
            if start and end and start > 0 and end > 0:
                raw[(cik, quarter)] = math.log(end / start)
        quarter = shift_quarters(quarter, 1)

    by_quarter: dict[date, list[float]] = defaultdict(list)
    for (_, quarter), growth in raw.items():
        if growth != FAILED:
            by_quarter[quarter].append(growth)
    medians = {quarter: statistics.median(values) for quarter, values in by_quarter.items()}
    return {
        key: growth if growth == FAILED else growth - medians[key[1]] for key, growth in raw.items()
    }


@dataclass(frozen=True)
class Observation:
    cik: int
    quarter: date
    outcome: float
    signalled: bool


def observations(
    outcome_by_key: dict[tuple[int, date], float],
    events: Iterable[Event],
    signals: frozenset[Signal] = frozenset(Signal),
) -> list[Observation]:
    """Every member-quarter with an outcome, marked signalled where an event falls in it."""
    flagged = {(e.cik, quarter_end(e.dated)) for e in events if e.signal in signals}
    return [
        Observation(cik, quarter, outcome, (cik, quarter) in flagged)
        for (cik, quarter), outcome in sorted(outcome_by_key.items())
    ]


def worse_after_signal(sample: Sequence[Observation]) -> float:
    """The probability a signalled outcome is below an unsignalled one, ties counting half."""
    signalled = sum(o.signalled for o in sample)
    unsignalled = len(sample) - signalled
    if signalled == 0 or unsignalled == 0:
        raise ValueError("the statistic needs both signalled and unsignalled member-quarters")
    ranks = average_ranks([o.outcome for o in sample])
    rank_sum = sum(rank for rank, o in zip(ranks, sample, strict=True) if o.signalled)
    above = rank_sum - signalled * (signalled + 1) / 2
    return 1 - above / (signalled * unsignalled)


def permutation_p_value(sample: Sequence[Observation], *, permutations: int, seed: int) -> float:
    """One-sided p-value for a statistic above 0.5, permuting signals within each quarter.

    Ranks are fixed under permutation, so each permutation draws, within every quarter, as
    many ranks as that quarter has signals, and only the signalled rank sum is recomputed.
    The observed labelling counts as one permutation, so the p-value is never zero.
    """
    observed = worse_after_signal(sample)
    ranks = average_ranks([o.outcome for o in sample])
    signalled = sum(o.signalled for o in sample)
    unsignalled = len(sample) - signalled

    strata: dict[date, list[float]] = defaultdict(list)
    counts: dict[date, int] = defaultdict(int)
    for rank, o in zip(ranks, sample, strict=True):
        strata[o.quarter].append(rank)
        counts[o.quarter] += o.signalled
    drawn = [(strata[q], counts[q]) for q in sorted(strata) if counts[q]]

    generator = random.Random(seed)
    at_least = 0
    for _ in range(permutations):
        rank_sum = sum(sum(generator.sample(pool, k)) for pool, k in drawn)
        above = rank_sum - signalled * (signalled + 1) / 2
        if 1 - above / (signalled * unsignalled) >= observed - 1e-12:
            at_least += 1
    return (at_least + 1) / (permutations + 1)


def bootstrap_interval(
    sample: Sequence[Observation], *, resamples: int, seed: int, level: float = 0.95
) -> Interval:
    """Percentile interval for the statistic, resampling members with all their quarters.

    A resample with no signalled or no unsignalled member-quarter has no statistic; such
    resamples are counted and left out.
    """
    by_member: dict[int, list[Observation]] = defaultdict(list)
    for o in sample:
        by_member[o.cik].append(o)
    members = sorted(by_member)
    generator = random.Random(seed)

    estimates: list[float] = []
    undefined = 0
    for _ in range(resamples):
        picked = [o for _ in members for o in by_member[generator.choice(members)]]
        try:
            estimates.append(worse_after_signal(picked))
        except ValueError:
            undefined += 1
    if not estimates:
        raise ValueError("every resample lacked signalled or unsignalled member-quarters")
    estimates.sort()
    tail = (1 - level) / 2
    return Interval(
        low=quantile(estimates, tail),
        high=quantile(estimates, 1 - tail),
        resamples=resamples,
        undefined=undefined,
    )


@dataclass(frozen=True)
class Inputs:
    reports: list[Report]
    revisions: list[Revision]
    deposits: dict[tuple[int, date], float]
    material_quarters: set[tuple[int, date]]
    failures: dict[int, date]
    last_quarter: date

    def events(self) -> list[Event]:
        events = [
            *timeliness_events(self.reports),
            *amendment_events(self.reports),
            *restatement_events(self.revisions),
            *delay_events(self.reports),
        ]
        return sorted(
            (e for e in events if quarter_end(e.dated) >= FIRST_QUARTER),
            key=lambda e: (e.cik, e.dated, e.signal),
        )

    def outcomes(self) -> dict[tuple[int, date], float]:
        return outcomes(self.deposits, self.material_quarters, self.failures, self.last_quarter)


def read_inputs(connection: duckdb.DuckDBPyConnection) -> Inputs:
    reports = [
        Report(*row)
        for row in connection.execute(
            """
            select cik, report_type, period_end, filing_date, verdict, notice_filing_date,
                   amendments, first_amendment_date
            from int_filing_timeliness
            order by cik, report_type, period_end
            """
        ).fetchall()
    ]
    tags = ", ".join(f"'{tag}'" for tag in sorted(RESTATEMENT_TAGS))
    revisions = [
        Revision(*row)
        for row in connection.execute(
            f"""
            select cik, tag, previous_value, revised_value, revised_accession, revised_filed,
                   revised_form
            from int_fact_revisions
            where taxonomy = 'us-gaap' and tag in ({tags})
            order by cik, revised_filed, revised_accession, tag
            """
        ).fetchall()
    ]
    deposits = {
        (cik, quarter): float(value)
        for cik, quarter, value in connection.execute(
            """
            select cik, quarter_end, total_deposits
            from int_deposit_balances
            where total_deposits is not null
            """
        ).fetchall()
    }
    material = {
        (cik, quarter)
        for cik, quarter in connection.execute(
            "select cik, event_quarter from bank_entity_events where material"
        ).fetchall()
    }
    failures = dict(
        connection.execute(
            "select cik, exit_date from dim_bank where exit_type = 'failure'"
        ).fetchall()
    )
    return Inputs(
        reports,
        revisions,
        deposits,
        material,
        failures,
        outcome_cutoff(max(quarter for _, quarter in deposits)),
    )


def outcome_cutoff(latest_quarter: date) -> date:
    """The quarter end outcome windows close by: the plan's, which the data must reach."""
    if latest_quarter < OUTCOMES_TO:
        raise ValueError(
            f"deposits end at {latest_quarter}, before {OUTCOMES_TO}, where the plan's sample closes"
        )
    return OUTCOMES_TO


@dataclass(frozen=True)
class Result:
    label: str
    member_quarters: int
    signalled: int
    members_signalled: int
    statistic: float
    p_value: float
    interval: Interval

    @property
    def shown(self) -> bool:
        return self.statistic > 0.5 and self.p_value < SIGNIFICANCE


def assess(
    label: str,
    sample: Sequence[Observation],
    *,
    permutations: int = PERMUTATIONS,
    resamples: int = RESAMPLES,
    seed: int = SEED,
) -> Result:
    return Result(
        label=label,
        member_quarters=len(sample),
        signalled=sum(o.signalled for o in sample),
        members_signalled=len({o.cik for o in sample if o.signalled}),
        statistic=worse_after_signal(sample),
        p_value=permutation_p_value(sample, permutations=permutations, seed=seed),
        interval=bootstrap_interval(sample, resamples=resamples, seed=seed),
    )


# The primary sample first, then each signal alone as specification 6.2 names them.
SAMPLES: dict[str, tuple[str, frozenset[Signal]]] = {
    "any": ("any of the four signals", frozenset(Signal)),
    Signal.TIMELINESS.value: (
        "deadline breached or report never filed",
        frozenset({Signal.TIMELINESS}),
    ),
    Signal.AMENDMENT.value: ("report amended", frozenset({Signal.AMENDMENT})),
    Signal.RESTATEMENT.value: (
        "headline figure restated by 1 percent or more",
        frozenset({Signal.RESTATEMENT}),
    ),
    Signal.DELAY.value: (
        "filed a week or more beyond the filer's median",
        frozenset({Signal.DELAY}),
    ),
}

RESULT_COLUMNS: tuple[str, ...] = (
    "sample",
    "description",
    "member_quarters",
    "signalled",
    "members_signalled",
    "statistic",
    "p_value",
    "interval_low",
    "interval_high",
    "undefined_resamples",
    "shown",
)


def result_frame(inputs: Inputs) -> pd.DataFrame:
    """One row per sample of specification 6.2, the primary result first."""
    events = inputs.events()
    outcome = inputs.outcomes()
    rows = []
    for name, (description, signals) in SAMPLES.items():
        result = assess(name, observations(outcome, events, signals))
        rows.append(
            {
                "sample": name,
                "description": description,
                "member_quarters": result.member_quarters,
                "signalled": result.signalled,
                "members_signalled": result.members_signalled,
                "statistic": result.statistic,
                "p_value": result.p_value,
                "interval_low": result.interval.low,
                "interval_high": result.interval.high,
                "undefined_resamples": result.interval.undefined,
                "shown": result.shown,
            }
        )
    return pd.DataFrame(rows, columns=list(RESULT_COLUMNS))


SIGNAL_COLUMNS: tuple[str, ...] = (
    "cik",
    "signal",
    "dated",
    "quarter",
    "detail",
    "excess_deposit_growth",
    "failed_in_window",
    "scored",
)


def signal_frame(inputs: Inputs) -> pd.DataFrame:
    """One row per event, with the excess deposit growth of its member-quarter where scored.

    An event whose member-quarter has no outcome, because the member left or a material
    entity event fell in the window, is kept and marked unscored rather than dropped.
    """
    outcome = inputs.outcomes()
    rows = []
    for event in inputs.events():
        quarter = quarter_end(event.dated)
        value = outcome.get((event.cik, quarter))
        rows.append(
            {
                "cik": event.cik,
                "signal": event.signal.value,
                "dated": event.dated,
                "quarter": quarter,
                "detail": event.detail,
                "excess_deposit_growth": None if value in (None, FAILED) else value,
                "failed_in_window": value == FAILED,
                "scored": value is not None,
            }
        )
    return pd.DataFrame(rows, columns=list(SIGNAL_COLUMNS))
