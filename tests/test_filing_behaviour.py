import math
from datetime import date

import pytest

from marketscope.filing_behaviour import (
    FAILED,
    Event,
    Inputs,
    Observation,
    Report,
    Result,
    Revision,
    Signal,
    amendment_events,
    assess,
    bootstrap_interval,
    delay_events,
    excess_delays,
    observations,
    outcome_cutoff,
    outcomes,
    permutation_p_value,
    quarter_end,
    restatement_events,
    shift_quarters,
    signal_frame,
    timeliness_events,
    worse_after_signal,
)
from marketscope.ranking import Interval


def report(
    period: date,
    filed: date | None,
    verdict: str | None = "on_time",
    notice: date | None = None,
    amendments: int = 0,
    first_amendment: date | None = None,
    cik: int = 1,
    report_type: str = "10-Q",
) -> Report:
    return Report(cik, report_type, period, filed, verdict, notice, amendments, first_amendment)


class TestQuarters:
    def test_quarter_end(self) -> None:
        assert quarter_end(date(2023, 5, 9)) == date(2023, 6, 30)
        assert quarter_end(date(2023, 12, 1)) == date(2023, 12, 31)

    def test_shift(self) -> None:
        assert shift_quarters(date(2023, 3, 31), -1) == date(2022, 12, 31)
        assert shift_quarters(date(2023, 3, 31), 4) == date(2024, 3, 31)
        assert shift_quarters(date(2023, 9, 30), 1) == date(2023, 12, 31)


class TestSignals:
    def test_a_breach_is_dated_by_its_notice(self) -> None:
        events = timeliness_events(
            [
                report(date(2023, 3, 31), None, "not_filed", notice=date(2023, 5, 9)),
                report(date(2023, 3, 31), date(2023, 5, 11), "late", cik=2),
                report(date(2023, 3, 31), date(2023, 5, 5), "on_time", cik=3),
            ]
        )
        assert [(e.cik, e.dated) for e in events] == [
            (1, date(2023, 5, 9)),
            (2, date(2023, 5, 11)),
        ]

    def test_a_breach_with_no_date_is_refused(self) -> None:
        with pytest.raises(ValueError, match="neither"):
            timeliness_events([report(date(2023, 3, 31), None, "not_filed")])

    def test_an_amendment_is_dated_by_the_first_amendment(self) -> None:
        events = amendment_events(
            [
                report(
                    date(2022, 12, 31),
                    date(2023, 2, 24),
                    amendments=2,
                    first_amendment=date(2023, 4, 28),
                )
            ]
        )
        assert [e.dated for e in events] == [date(2023, 4, 28)]

    def test_restatement_needs_a_headline_figure_moved_by_the_threshold(self) -> None:
        def revision(
            tag: str, before: float, after: float, accession: str = "x", form: str = "10-K"
        ) -> Revision:
            return Revision(1, tag, before, after, accession, date(2023, 2, 24), form)

        events = restatement_events(
            [
                revision("NetIncomeLoss", 100.0, 102.0),
                revision("Assets", 1000.0, 1011.0),
                revision("Assets", 1000.0, 1009.0, accession="y"),
                revision("OtherNoninterestExpense", 10.0, 20.0, accession="z"),
                revision("Deposits", 0.0, 5.0, accession="w"),
                revision("Assets", 1000.0, 1100.0, accession="v", form="8-K"),
            ]
        )
        assert len(events) == 1
        assert events[0].detail == "Assets, NetIncomeLoss"

    def test_delay_is_measured_against_the_previous_eight(self) -> None:
        periods = [
            date(2020, 3, 31),
            date(2020, 6, 30),
            date(2020, 9, 30),
            date(2020, 12, 31),
            date(2021, 3, 31),
            date(2021, 6, 30),
        ]
        lags = [35, 36, 35, 34, 35, 44]
        reports = [
            report(p, date.fromordinal(p.toordinal() + lag), report_type="10-Q")
            for p, lag in zip(periods, lags, strict=True)
        ]
        delays = excess_delays(reports)
        assert [d.excess_days for d in delays] == [0.0, 9.0]
        assert [e.dated for e in delay_events(reports)] == [date(2021, 8, 13)]

    def test_too_little_history_is_not_judged(self) -> None:
        reports = [
            report(date(2020, 3, 31), date(2020, 5, 5)),
            report(date(2020, 6, 30), date(2020, 9, 30)),
        ]
        assert excess_delays(reports) == []


QUARTERS = [shift_quarters(date(2009, 6, 30), step) for step in range(6)]


class TestOutcomes:
    def deposits(self, cik: int, values: list[float]) -> dict[tuple[int, date], float]:
        return {(cik, q): v for q, v in zip(QUARTERS, values, strict=True)}

    def test_growth_is_measured_against_the_median_member(self) -> None:
        balances = {
            **self.deposits(1, [100, 100, 100, 100, 110, 110]),
            **self.deposits(2, [100, 100, 100, 100, 100, 100]),
            **self.deposits(3, [100, 100, 100, 100, 90, 90]),
        }
        result = outcomes(balances, set(), {}, last_quarter=QUARTERS[4])
        assert set(result) == {
            (1, date(2009, 9, 30)),
            (2, date(2009, 9, 30)),
            (3, date(2009, 9, 30)),
        }
        assert result[(1, date(2009, 9, 30))] == pytest.approx(math.log(1.1))
        assert result[(2, date(2009, 9, 30))] == 0

    def test_a_material_event_in_the_window_excludes_it(self) -> None:
        balances = {**self.deposits(1, [100] * 6), **self.deposits(2, [100] * 6)}
        result = outcomes(balances, {(1, QUARTERS[3])}, {}, last_quarter=QUARTERS[5])
        assert (1, date(2009, 9, 30)) not in result
        assert (1, date(2009, 12, 31)) not in result
        assert (2, date(2009, 9, 30)) in result

    def test_a_failure_in_the_window_ranks_worst(self) -> None:
        balances = {**self.deposits(1, [100, 100, 100, 0, 0, 0]), **self.deposits(2, [100] * 6)}
        failures = {1: QUARTERS[3]}
        result = outcomes(
            {k: v for k, v in balances.items() if v}, set(), failures, last_quarter=QUARTERS[4]
        )
        assert result[(1, date(2009, 9, 30))] == FAILED
        assert result[(2, date(2009, 9, 30))] == 0


def sample(signalled_outcomes: list[float], unsignalled_outcomes: list[float]) -> list[Observation]:
    quarter = date(2015, 3, 31)
    return [
        Observation(cik, quarter, value, True) for cik, value in enumerate(signalled_outcomes)
    ] + [
        Observation(100 + cik, quarter, value, False)
        for cik, value in enumerate(unsignalled_outcomes)
    ]


class TestStatistic:
    def test_probability_of_a_worse_outcome(self) -> None:
        assert worse_after_signal(sample([-1.0], [0.0, 1.0])) == 1.0
        assert worse_after_signal(sample([2.0], [0.0, 1.0])) == 0.0
        assert worse_after_signal(sample([0.5], [0.0, 1.0])) == 0.5
        assert worse_after_signal(sample([0.0], [0.0])) == 0.5

    def test_a_failure_is_worse_than_any_survivor(self) -> None:
        assert worse_after_signal(sample([FAILED], [-5.0, 0.0])) == 1.0

    def test_a_sample_without_both_groups_is_refused(self) -> None:
        with pytest.raises(ValueError, match="both"):
            worse_after_signal(sample([1.0], []))

    def test_signals_on_the_worst_outcomes_are_unlikely_by_chance(self) -> None:
        data = sample([-3.0, -2.0, -1.5], [float(v) for v in range(20)])
        assert permutation_p_value(data, permutations=2000, seed=1) < 0.01

    def test_signals_on_ordinary_outcomes_are_not(self) -> None:
        data = sample([5.0, 10.0, 15.0], [float(v) for v in range(20)])
        assert permutation_p_value(data, permutations=2000, seed=1) > 0.3

    def test_permutation_keeps_each_quarter_to_its_own_signals(self) -> None:
        # Every signal falls in a quarter of uniformly poor outcomes; within it the signals
        # are no worse than their neighbours, so the test must not credit them.
        bad = [Observation(cik, date(2020, 3, 31), -10.0 - cik % 2, cik < 2) for cik in range(4)]
        good = [Observation(10 + cik, date(2021, 3, 31), float(cik), False) for cik in range(20)]
        assert worse_after_signal(bad + good) > 0.9
        assert permutation_p_value(bad + good, permutations=2000, seed=1) > 0.1

    def test_the_bootstrap_resamples_members(self) -> None:
        data = sample([-3.0, -2.0, -1.5], [float(v) for v in range(20)])
        interval = bootstrap_interval(data, resamples=500, seed=1)
        assert 0.8 <= interval.low <= interval.high <= 1.0
        assert interval.undefined > 0


def test_observations_mark_the_quarter_an_event_falls_in() -> None:
    result = observations(
        {(1, date(2023, 6, 30)): -0.2, (1, date(2023, 9, 30)): 0.0, (2, date(2023, 6, 30)): 0.1},
        [
            Event(1, Signal.TIMELINESS, date(2023, 5, 9), "not_filed"),
            Event(2, Signal.AMENDMENT, date(2023, 4, 2), "10-K"),
        ],
        signals=frozenset({Signal.TIMELINESS}),
    )
    assert [o.signalled for o in result] == [True, False, False]


def test_a_result_is_shown_only_above_half_and_below_the_significance_level() -> None:
    interval = Interval(0.4, 0.6, 10, 0)
    assert Result("x", 10, 2, 2, 0.53, 0.04, interval).shown
    assert not Result("x", 10, 2, 2, 0.53, 0.06, interval).shown
    assert not Result("x", 10, 2, 2, 0.47, 0.01, interval).shown


def test_assess_counts_what_it_rests_on() -> None:
    data = sample([-3.0, -2.0, -1.5], [float(v) for v in range(20)])
    result = assess("x", data, permutations=200, resamples=100, seed=1)
    assert (result.member_quarters, result.signalled, result.members_signalled) == (23, 3, 3)
    assert result.statistic == 1.0


def test_signal_frame_keeps_unscored_events_and_marks_failures() -> None:
    quarters = [shift_quarters(date(2009, 6, 30), step) for step in range(6)]
    deposits = {(1, q): 100.0 for q in quarters} | {(2, q): 100.0 for q in quarters[:3]}
    inputs = Inputs(
        reports=[
            report(quarters[1], None, "not_filed", notice=date(2009, 8, 10), cik=2),
            report(quarters[1], date(2009, 8, 12), "late", cik=1),
            report(quarters[4], date(2010, 8, 12), "late", cik=1),
        ],
        revisions=[],
        deposits=deposits,
        material_quarters=set(),
        failures={2: quarters[3]},
        last_quarter=quarters[4],
    )
    frame = signal_frame(inputs)
    first = frame[frame.quarter == quarters[1]].set_index("cik")
    assert first.loc[2, "failed_in_window"]
    assert first.loc[2, "scored"]
    assert first[["excess_deposit_growth"]].loc[[2]].isna().all().all()
    assert not first.loc[1, "failed_in_window"]
    assert not frame.loc[frame.dated == date(2010, 8, 12), "scored"].any()


def test_the_sample_closes_where_the_plan_was_fixed_whatever_the_load_reaches() -> None:
    assert outcome_cutoff(date(2026, 6, 30)) == date(2026, 6, 30)
    assert outcome_cutoff(date(2027, 3, 31)) == date(2026, 6, 30)


def test_a_load_that_ends_before_the_plan_cannot_compute_it() -> None:
    with pytest.raises(ValueError, match="before 2026-06-30"):
        outcome_cutoff(date(2026, 3, 31))
