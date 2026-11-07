"""Statutory filing deadlines for 10-K and 10-Q reports, and whether a filing met its own.

A periodic report is due a fixed number of calendar days after its period ends, set by the
filer's category, which in turn is set by its public float (Exchange Act Rule 12b-2). A
deadline that falls on a weekend or federal holiday moves to the next business day (Rule
0-3). A filer that files Form 12b-25 by the next business day after the deadline is granted
15 more calendar days for a 10-K and 5 for a 10-Q, and a report filed within them is deemed
timely (Rule 12b-25(b)).

The deadlines below are those in force for fiscal periods ending on or after 15 December
2008, after the last phase-in of the accelerated deadlines. XBRL, and so every float this
module reads, begins in 2009, so nothing earlier is judged.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from enum import StrEnum
from functools import cache

RULES_IN_FORCE_FROM = date(2008, 12, 15)


class FilerCategory(StrEnum):
    LARGE_ACCELERATED = "large_accelerated"
    ACCELERATED = "accelerated"
    NON_ACCELERATED = "non_accelerated"


class Verdict(StrEnum):
    ON_TIME = "on_time"
    WITHIN_EXTENSION = "within_extension"
    LATE = "late"
    NOT_FILED = "not_filed"


# Days after the period end, by report and category.
DUE_DAYS: dict[str, dict[FilerCategory, int]] = {
    "10-K": {
        FilerCategory.LARGE_ACCELERATED: 60,
        FilerCategory.ACCELERATED: 75,
        FilerCategory.NON_ACCELERATED: 90,
    },
    "10-Q": {
        FilerCategory.LARGE_ACCELERATED: 40,
        FilerCategory.ACCELERATED: 40,
        FilerCategory.NON_ACCELERATED: 45,
    },
}

EXTENSION_DAYS: dict[str, int] = {"10-K": 15, "10-Q": 5}

# Rule 12b-2 enters a category at one float and leaves it only below a lower one, so a filer
# near a threshold does not change category every year.
ENTER_LARGE = 700_000_000.0
ENTER_ACCELERATED = 75_000_000.0
EXIT_LARGE = 560_000_000.0
EXIT_ACCELERATED = 50_000_000.0


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> date:
    first = date(year, month, 1)
    offset = (weekday - first.weekday()) % 7
    return first + timedelta(days=offset + 7 * (n - 1))


def _last_weekday(year: int, month: int, weekday: int) -> date:
    following = date(year + (month == 12), month % 12 + 1, 1)
    last = following - timedelta(days=1)
    return last - timedelta(days=(last.weekday() - weekday) % 7)


def _observed(day: date) -> date:
    if day.weekday() == 5:
        return day - timedelta(days=1)
    if day.weekday() == 6:
        return day + timedelta(days=1)
    return day


@cache
def federal_holidays(year: int) -> frozenset[date]:
    """The federal holidays observed in a calendar year, as 5 U.S.C. 6103 sets them.

    A fixed-date holiday on a Saturday is observed the Friday before, which for New Year's
    Day falls in the previous calendar year and is returned with that year. Closures by
    executive order, such as national days of mourning, are not included.
    """
    days = {
        _nth_weekday(year, 1, 0, 3),
        _nth_weekday(year, 2, 0, 3),
        _last_weekday(year, 5, 0),
        _observed(date(year, 7, 4)),
        _nth_weekday(year, 9, 0, 1),
        _nth_weekday(year, 10, 0, 2),
        _observed(date(year, 11, 11)),
        _nth_weekday(year, 11, 3, 4),
        _observed(date(year, 12, 25)),
    }
    if year >= 2021:
        days.add(_observed(date(year, 6, 19)))
    new_year = _observed(date(year, 1, 1))
    if new_year.year == year:
        days.add(new_year)
    following_new_year = _observed(date(year + 1, 1, 1))
    if following_new_year.year == year:
        days.add(following_new_year)
    return frozenset(days)


def is_business_day(day: date) -> bool:
    return day.weekday() < 5 and day not in federal_holidays(day.year)


def on_or_after_business_day(day: date) -> date:
    """The day itself if it is a business day, otherwise the next one (Rule 0-3)."""
    while not is_business_day(day):
        day += timedelta(days=1)
    return day


def next_business_day(day: date) -> date:
    return on_or_after_business_day(day + timedelta(days=1))


def next_category(public_float: float, previous: FilerCategory | None) -> FilerCategory:
    """The category a public float places a filer in, given the category it held before.

    A float of zero means no common equity held by non-affiliates: a registrant filing
    against debt alone, or a company before its listing. Such a filer is non-accelerated.
    """
    if public_float < 0:
        raise ValueError(f"a public float cannot be negative: {public_float}")
    if previous is FilerCategory.LARGE_ACCELERATED:
        if public_float >= EXIT_LARGE:
            return FilerCategory.LARGE_ACCELERATED
        if public_float >= EXIT_ACCELERATED:
            return FilerCategory.ACCELERATED
        return FilerCategory.NON_ACCELERATED
    if public_float >= ENTER_LARGE:
        return FilerCategory.LARGE_ACCELERATED
    threshold = EXIT_ACCELERATED if previous is FilerCategory.ACCELERATED else ENTER_ACCELERATED
    if public_float >= threshold:
        return FilerCategory.ACCELERATED
    return FilerCategory.NON_ACCELERATED


@dataclass(frozen=True)
class FloatReport:
    """A public float as a 10-K states it, measured at the end of its fiscal second quarter."""

    measured_on: date
    value: float


def categories_by_year_end(
    year_ends: list[date], floats: list[FloatReport]
) -> dict[date, FilerCategory | None]:
    """The category determined at each fiscal year end, from the float measured within it.

    A filer's category is set at the end of each fiscal year from the float measured at the
    end of that year's second quarter, so the float belonging to a year end is the latest
    one measured in the twelve months to it. A year end with no float has no category, and
    the next year starts again from the entry thresholds.
    """
    categories: dict[date, FilerCategory | None] = {}
    previous: FilerCategory | None = None
    for year_end in sorted(year_ends):
        window = [
            report
            for report in floats
            if year_end - timedelta(days=366) < report.measured_on <= year_end
        ]
        if not window:
            categories[year_end] = previous = None
            continue
        latest = max(window, key=lambda report: report.measured_on)
        categories[year_end] = previous = next_category(latest.value, previous)
    return categories


def governing_year_end(report_type: str, period_end: date, year_ends: list[date]) -> date | None:
    """The fiscal year end whose category sets a report's deadline.

    A 10-K is judged by the category determined at the end of the year it reports. A 10-Q is
    judged by the category determined at the last year end before its quarter.
    """
    if report_type == "10-K":
        return period_end if period_end in year_ends else None
    if report_type == "10-Q":
        earlier = [year_end for year_end in year_ends if year_end < period_end]
        return max(earlier) if earlier else None
    raise ValueError(f"not a periodic report: {report_type}")


def statutory_deadline(report_type: str, period_end: date, category: FilerCategory) -> date:
    """The last day a report can be filed on time, after Rule 0-3 moves it off a holiday."""
    if period_end < RULES_IN_FORCE_FROM:
        raise ValueError(f"no deadline is judged for a period ending {period_end}")
    return on_or_after_business_day(period_end + timedelta(days=DUE_DAYS[report_type][category]))


def extended_deadline(report_type: str, deadline: date) -> date:
    """The last day a report is deemed timely once a 12b-25 notice has been filed."""
    return on_or_after_business_day(deadline + timedelta(days=EXTENSION_DAYS[report_type]))


def notice_in_time(notice_filed: date, deadline: date) -> bool:
    """A 12b-25 notice secures the extension only if filed by the business day after the deadline."""
    return notice_filed <= next_business_day(deadline)


def verdict(
    report_type: str, filed: date | None, deadline: date, notice_filed: date | None
) -> Verdict:
    """A report announced late and never filed is `not_filed`, which is not the same as late."""
    if filed is None:
        return Verdict.NOT_FILED
    if filed <= deadline:
        return Verdict.ON_TIME
    if (
        notice_filed is not None
        and notice_in_time(notice_filed, deadline)
        and filed <= extended_deadline(report_type, deadline)
    ):
        return Verdict.WITHIN_EXTENSION
    return Verdict.LATE
