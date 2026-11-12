"""One row per periodic report: when it was due, when it was filed, and what followed it.

Each 10-K and 10-Q is matched to the Form 12b-25 notice that delayed it and the amendments
that changed it, and judged against its statutory deadline (decision 0048). A notice whose
report never followed stands as a report of its own, unfiled, since a bank that announces a
late report and then fails before filing it is the case the filing behaviour question is
most concerned with.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import date, timedelta

import pandas as pd

from marketscope.filing_deadlines import (
    RULES_IN_FORCE_FROM,
    FilerCategory,
    FloatReport,
    categories_by_year_end,
    extended_deadline,
    governing_year_end,
    notice_in_time,
    statutory_deadline,
    verdict,
)

# A fiscal quarter that ends on the last Friday of its month, as Goldman Sachs's did to 2009,
# lies within a week of the month end. A period further from one is a date EDGAR holds
# wrongly, such as KeyCorp's 2013Q1 10-Q dated 15 March.
MISDATED_AFTER_DAYS = 7


@dataclass(frozen=True)
class Filing:
    cik: int
    accession_number: str
    report_type: str
    filing_role: str
    is_transition_report: bool
    report_date: date
    filing_date: date


RECORD_COLUMNS: tuple[str, ...] = (
    "cik",
    "report_type",
    "period_end",
    "accession_number",
    "filing_date",
    "days_after_period",
    "filer_category",
    "deadline",
    "notice_accession",
    "notice_filing_date",
    "notice_in_time",
    "extended_deadline",
    "verdict",
    "days_past_deadline",
    "category_sensitive",
    "amendments",
    "first_amendment_date",
    "unjudged_reason",
)


def _days_from_month_end(day: date) -> int:
    following = date(day.year + (day.month == 12), day.month % 12 + 1, 1)
    month_end = following - timedelta(days=1)
    previous_month_end = date(day.year, day.month, 1) - timedelta(days=1)
    return min((month_end - day).days, (day - previous_month_end).days)


def _match_notice(notice: Filing, originals: list[Filing]) -> Filing | None:
    """The report a notice delayed: the one for its period, or else the latest still unfiled.

    EDGAR records a notice's period as the filer gave it. Valley National's notice for its
    2019 10-K gives the day the report fell due, so where no report covers the stated
    period the notice is matched to the latest report of its type ending on or before it
    that was not yet filed when the notice was.
    """
    same_type = [o for o in originals if o.report_type == notice.report_type]
    for original in same_type:
        if original.report_date == notice.report_date:
            return original
    pending = [
        o
        for o in same_type
        if o.report_date <= notice.report_date and o.filing_date >= notice.filing_date
    ]
    return max(pending, key=lambda o: o.report_date) if pending else None


def _unjudged_reason(
    report: Filing, category: FilerCategory | None, year_end: date | None
) -> str | None:
    if report.is_transition_report:
        return "transition_report"
    if report.report_date < RULES_IN_FORCE_FROM:
        return "before_rules"
    if _days_from_month_end(report.report_date) > MISDATED_AFTER_DAYS:
        return "period_misdated"
    if year_end is None or category is None:
        return "no_category"
    return None


def filing_record(filings: list[Filing], floats: dict[int, list[FloatReport]]) -> pd.DataFrame:
    """Judge every original report, and every notice whose report never came, against its deadline."""
    by_cik: dict[int, list[Filing]] = defaultdict(list)
    for filing in filings:
        by_cik[filing.cik].append(filing)

    rows: list[dict[str, object]] = []
    for cik, own in sorted(by_cik.items()):
        originals = [f for f in own if f.filing_role == "original"]
        notices = [f for f in own if f.filing_role == "late_notice"]
        amendments = [f for f in own if f.filing_role == "amendment"]

        year_ends = sorted(
            {o.report_date for o in originals if o.report_type == "10-K"}
            - {o.report_date for o in originals if o.is_transition_report}
        )
        categories = categories_by_year_end(year_ends, floats.get(cik, []))

        notice_for: dict[str, Filing] = {}
        unfiled: list[Filing] = []
        for late_notice in sorted(notices, key=lambda n: n.filing_date):
            matched = _match_notice(late_notice, originals)
            if matched is None:
                unfiled.append(late_notice)
            else:
                notice_for.setdefault(matched.accession_number, late_notice)

        reports: list[tuple[Filing, Filing | None, bool]] = [
            (o, notice_for.get(o.accession_number), True) for o in originals
        ] + [(n, n, False) for n in unfiled]

        for report, notice, filed in reports:
            year_end = governing_year_end(report.report_type, report.report_date, year_ends)
            category = categories.get(year_end) if year_end is not None else None
            reason = _unjudged_reason(report, category, year_end)
            changes = sorted(
                a.filing_date
                for a in amendments
                if a.report_type == report.report_type and a.report_date == report.report_date
            )
            row: dict[str, object] = {
                "cik": cik,
                "report_type": report.report_type,
                "period_end": report.report_date,
                "accession_number": report.accession_number if filed else None,
                "filing_date": report.filing_date if filed else None,
                "days_after_period": (report.filing_date - report.report_date).days
                if filed
                else None,
                "filer_category": category.value if category is not None else None,
                "deadline": None,
                "notice_accession": notice.accession_number if notice else None,
                "notice_filing_date": notice.filing_date if notice else None,
                "notice_in_time": None,
                "extended_deadline": None,
                "verdict": None,
                "days_past_deadline": None,
                "category_sensitive": None,
                "amendments": len(changes) if filed else 0,
                "first_amendment_date": changes[0] if changes and filed else None,
                "unjudged_reason": reason,
            }
            if reason is None and category is not None:
                filed_on = report.filing_date if filed else None
                notice_date = notice.filing_date if notice else None
                due = statutory_deadline(report.report_type, report.report_date, category)
                outcome = verdict(report.report_type, filed_on, due, notice_date)
                outcomes = {
                    verdict(
                        report.report_type,
                        filed_on,
                        statutory_deadline(report.report_type, report.report_date, other),
                        notice_date,
                    )
                    for other in FilerCategory
                }
                row.update(
                    deadline=due,
                    notice_in_time=notice_in_time(notice_date, due) if notice_date else None,
                    extended_deadline=extended_deadline(report.report_type, due)
                    if notice_date
                    else None,
                    verdict=outcome.value,
                    days_past_deadline=(filed_on - due).days if filed_on else None,
                    category_sensitive=len(outcomes) > 1,
                )
            rows.append(row)

    frame = pd.DataFrame(rows, columns=list(RECORD_COLUMNS))
    # A count of days is whole; pandas would hold a column with any missing value as floats,
    # and the warehouse would type it DOUBLE.
    for column in ("days_after_period", "days_past_deadline", "amendments"):
        frame[column] = frame[column].astype("Int64")
    duplicated = frame.duplicated(["cik", "report_type", "period_end"], keep=False)
    if duplicated.any():
        repeated = frame.loc[duplicated, ["cik", "report_type", "period_end"]]
        raise ValueError(f"more than one report for a period:\n{repeated.to_string()}")
    return frame.sort_values(["cik", "period_end", "report_type"], ignore_index=True)
