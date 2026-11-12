from datetime import date

import pandas as pd
import pytest

from marketscope.filing_deadlines import FloatReport
from marketscope.filing_record import Filing, filing_record

CIK = 1


def report(
    report_type: str,
    period: date,
    filed: date,
    role: str = "original",
    accession: str | None = None,
    transition: bool = False,
) -> Filing:
    return Filing(
        cik=CIK,
        accession_number=accession or f"{role}-{report_type}-{period}-{filed}",
        report_type=report_type,
        filing_role=role,
        is_transition_report=transition,
        report_date=period,
        filing_date=filed,
    )


LARGE_FLOATS = {CIK: [FloatReport(date(2021, 6, 30), 5e9), FloatReport(date(2022, 6, 30), 5e9)]}

ANNUALS = [
    report("10-K", date(2021, 12, 31), date(2022, 2, 25)),
    report("10-K", date(2022, 12, 31), date(2023, 2, 24)),
]


def row(frame: pd.DataFrame, report_type: str, period: date) -> pd.Series:
    match = frame[(frame.report_type == report_type) & (frame.period_end == period)]
    assert len(match) == 1
    return match.iloc[0]


def test_a_report_filed_by_its_deadline_is_on_time() -> None:
    frame = filing_record(
        [*ANNUALS, report("10-Q", date(2022, 9, 30), date(2022, 11, 4))], LARGE_FLOATS
    )
    quarter = row(frame, "10-Q", date(2022, 9, 30))
    assert quarter.filer_category == "large_accelerated"
    assert quarter.deadline == date(2022, 11, 9)
    assert quarter.verdict == "on_time"
    assert quarter.days_after_period == 35


def test_a_notice_is_matched_to_its_report_and_extends_it() -> None:
    frame = filing_record(
        [
            *ANNUALS,
            report("10-Q", date(2022, 9, 30), date(2022, 11, 14)),
            report("10-Q", date(2022, 9, 30), date(2022, 11, 10), role="late_notice"),
        ],
        LARGE_FLOATS,
    )
    quarter = row(frame, "10-Q", date(2022, 9, 30))
    assert quarter.notice_in_time
    assert quarter.verdict == "within_extension"
    assert quarter.days_past_deadline == 5


def test_a_notice_dated_on_the_due_day_is_matched_to_the_report_still_unfiled() -> None:
    # Valley National's notice for its 2019 10-K gives 2 March 2020 as its period.
    annuals = [
        report("10-K", date(2018, 12, 31), date(2019, 2, 27)),
        report("10-K", date(2019, 12, 31), date(2020, 3, 10)),
    ]
    floats = {CIK: [FloatReport(date(2019, 6, 30), 3e9)]}
    notice = report("10-K", date(2020, 3, 2), date(2020, 3, 3), role="late_notice")
    frame = filing_record([*annuals, notice], floats)
    assert len(frame) == 2
    annual = row(frame, "10-K", date(2019, 12, 31))
    assert annual.notice_filing_date == date(2020, 3, 3)
    assert annual.verdict == "within_extension"


def test_a_notice_whose_report_never_came_stands_as_an_unfiled_report() -> None:
    notice = report("10-Q", date(2023, 3, 31), date(2023, 5, 9), role="late_notice")
    frame = filing_record([*ANNUALS, notice], LARGE_FLOATS)
    quarter = row(frame, "10-Q", date(2023, 3, 31))
    assert quarter.verdict == "not_filed"
    assert pd.isna(quarter.filing_date)
    assert pd.isna(quarter.accession_number)
    assert quarter.notice_accession == notice.accession_number


def test_amendments_are_counted_on_the_report_they_change() -> None:
    frame = filing_record(
        [
            *ANNUALS,
            report("10-K", date(2022, 12, 31), date(2023, 4, 28), role="amendment"),
            report("10-K", date(2022, 12, 31), date(2023, 3, 10), role="amendment"),
        ],
        LARGE_FLOATS,
    )
    annual = row(frame, "10-K", date(2022, 12, 31))
    assert annual.amendments == 2
    assert annual.first_amendment_date == date(2023, 3, 10)
    assert row(frame, "10-K", date(2021, 12, 31)).amendments == 0


def test_a_verdict_that_turns_on_the_category_is_marked() -> None:
    frame = filing_record(
        [*ANNUALS, report("10-Q", date(2022, 9, 30), date(2022, 11, 10))], LARGE_FLOATS
    )
    quarter = row(frame, "10-Q", date(2022, 9, 30))
    assert quarter.verdict == "late"
    assert quarter.category_sensitive


def test_reports_that_cannot_be_judged_say_why() -> None:
    frame = filing_record(
        [
            *ANNUALS,
            report("10-Q", date(2008, 9, 30), date(2008, 11, 7)),
            report("10-Q", date(2021, 3, 31), date(2021, 5, 5)),
            report("10-Q", date(2022, 3, 15), date(2022, 5, 1)),
            report("10-Q", date(2022, 7, 31), date(2022, 9, 9), transition=True),
        ],
        LARGE_FLOATS,
    )
    reasons = dict(zip(frame.period_end, frame.unjudged_reason, strict=True))
    assert reasons[date(2008, 9, 30)] == "before_rules"
    assert reasons[date(2021, 3, 31)] == "no_category"
    assert reasons[date(2022, 3, 15)] == "period_misdated"
    assert reasons[date(2022, 7, 31)] == "transition_report"
    assert frame.loc[frame.unjudged_reason.notna(), "verdict"].isna().all()


def test_two_reports_for_one_period_are_refused() -> None:
    with pytest.raises(ValueError, match="more than one report"):
        filing_record(
            [
                *ANNUALS,
                report("10-Q", date(2022, 9, 30), date(2022, 11, 4), accession="a"),
                report("10-Q", date(2022, 9, 30), date(2022, 11, 7), accession="b"),
            ],
            LARGE_FLOATS,
        )


def test_day_counts_are_whole_numbers_with_gaps_left_empty() -> None:
    notice = report("10-Q", date(2023, 3, 31), date(2023, 5, 9), role="late_notice")
    frame = filing_record([*ANNUALS, notice], LARGE_FLOATS)
    for column in ("days_after_period", "days_past_deadline", "amendments"):
        assert str(frame[column].dtype) == "Int64"
    assert frame["days_after_period"].isna().sum() == 1
