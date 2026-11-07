from datetime import date

import pytest

from marketscope.filing_deadlines import (
    FilerCategory,
    FloatReport,
    Verdict,
    categories_by_year_end,
    extended_deadline,
    federal_holidays,
    governing_year_end,
    is_business_day,
    next_category,
    notice_in_time,
    on_or_after_business_day,
    statutory_deadline,
    verdict,
)

LARGE = FilerCategory.LARGE_ACCELERATED
ACCELERATED = FilerCategory.ACCELERATED
NON = FilerCategory.NON_ACCELERATED


class TestFederalHolidays:
    def test_floating_holidays_fall_on_their_weekday(self) -> None:
        holidays = federal_holidays(2023)
        assert date(2023, 1, 16) in holidays  # third Monday of January
        assert date(2023, 2, 20) in holidays
        assert date(2023, 5, 29) in holidays  # last Monday of May
        assert date(2023, 9, 4) in holidays
        assert date(2023, 10, 9) in holidays
        assert date(2023, 11, 23) in holidays  # fourth Thursday of November

    def test_a_sunday_holiday_is_observed_on_the_monday(self) -> None:
        assert date(2022, 12, 26) in federal_holidays(2022)
        assert date(2023, 11, 10) in federal_holidays(2023)  # Veterans Day on a Saturday

    def test_a_saturday_new_year_is_observed_in_the_old_year(self) -> None:
        assert date(2021, 12, 31) in federal_holidays(2021)
        assert date(2022, 1, 1) not in federal_holidays(2022)

    def test_juneteenth_only_from_2021(self) -> None:
        assert date(2020, 6, 19) not in federal_holidays(2020)
        assert date(2023, 6, 19) in federal_holidays(2023)


class TestBusinessDays:
    def test_weekends_and_holidays_are_not_business_days(self) -> None:
        assert not is_business_day(date(2023, 3, 4))
        assert not is_business_day(date(2023, 9, 4))
        assert is_business_day(date(2023, 9, 5))

    def test_a_deadline_moves_past_a_weekend_and_a_holiday(self) -> None:
        # Saturday 9 November 2019; Monday 11 November is Veterans Day.
        assert on_or_after_business_day(date(2019, 11, 9)) == date(2019, 11, 12)


class TestCategory:
    def test_entry_thresholds(self) -> None:
        assert next_category(700e6, None) is LARGE
        assert next_category(699e6, None) is ACCELERATED
        assert next_category(75e6, None) is ACCELERATED
        assert next_category(74e6, None) is NON

    def test_a_filer_leaves_a_category_only_below_the_exit_threshold(self) -> None:
        assert next_category(600e6, LARGE) is LARGE
        assert next_category(559e6, LARGE) is ACCELERATED
        assert next_category(60e6, ACCELERATED) is ACCELERATED
        assert next_category(49e6, ACCELERATED) is NON

    def test_zero_float_is_non_accelerated(self) -> None:
        assert next_category(0.0, LARGE) is NON

    def test_a_negative_float_is_refused(self) -> None:
        with pytest.raises(ValueError, match="negative"):
            next_category(-1.0, None)

    def test_categories_carry_from_year_to_year(self) -> None:
        year_ends = [date(2010, 12, 31), date(2011, 12, 31), date(2012, 12, 31)]
        floats = [
            FloatReport(date(2010, 6, 30), 800e6),
            FloatReport(date(2011, 6, 30), 600e6),
            FloatReport(date(2012, 6, 30), 650e6),
        ]
        assert categories_by_year_end(year_ends, floats) == {
            date(2010, 12, 31): LARGE,
            date(2011, 12, 31): LARGE,
            date(2012, 12, 31): LARGE,
        }

    def test_a_year_without_a_float_has_no_category_and_breaks_the_chain(self) -> None:
        year_ends = [date(2010, 12, 31), date(2011, 12, 31), date(2012, 12, 31)]
        floats = [FloatReport(date(2010, 6, 30), 800e6), FloatReport(date(2012, 6, 30), 600e6)]
        categories = categories_by_year_end(year_ends, floats)
        assert categories[date(2011, 12, 31)] is None
        assert categories[date(2012, 12, 31)] is ACCELERATED


YEAR_ENDS = [date(2021, 12, 31), date(2022, 12, 31)]


class TestGoverningYearEnd:
    def test_a_10k_takes_its_own_year(self) -> None:
        assert governing_year_end("10-K", date(2022, 12, 31), YEAR_ENDS) == date(2022, 12, 31)

    def test_a_10q_takes_the_year_before_it(self) -> None:
        assert governing_year_end("10-Q", date(2022, 9, 30), YEAR_ENDS) == date(2021, 12, 31)

    def test_a_report_with_no_year_end_to_judge_it_by(self) -> None:
        assert governing_year_end("10-Q", date(2021, 3, 31), YEAR_ENDS) is None
        assert governing_year_end("10-K", date(2020, 12, 31), YEAR_ENDS) is None

    def test_any_other_form_is_refused(self) -> None:
        with pytest.raises(ValueError, match="periodic"):
            governing_year_end("8-K", date(2022, 9, 30), YEAR_ENDS)


class TestDeadline:
    def test_days_by_category(self) -> None:
        assert statutory_deadline("10-K", date(2022, 12, 31), LARGE) == date(2023, 3, 1)
        assert statutory_deadline("10-K", date(2022, 12, 31), ACCELERATED) == date(2023, 3, 16)
        assert statutory_deadline("10-K", date(2022, 12, 31), NON) == date(2023, 3, 31)
        assert statutory_deadline("10-Q", date(2023, 3, 31), LARGE) == date(2023, 5, 10)
        assert statutory_deadline("10-Q", date(2023, 3, 31), NON) == date(2023, 5, 15)

    def test_a_deadline_on_a_weekend_moves_to_monday(self) -> None:
        # Sixty days after 31 December 2019 is Saturday 29 February 2020.
        assert statutory_deadline("10-K", date(2019, 12, 31), LARGE) == date(2020, 3, 2)

    def test_periods_before_the_rules_are_not_judged(self) -> None:
        with pytest.raises(ValueError, match="no deadline"):
            statutory_deadline("10-Q", date(2008, 9, 30), LARGE)

    def test_extension(self) -> None:
        assert extended_deadline("10-K", date(2023, 3, 1)) == date(2023, 3, 16)
        assert extended_deadline("10-Q", date(2023, 5, 10)) == date(2023, 5, 15)


class TestVerdict:
    deadline = date(2023, 3, 1)

    def test_on_the_deadline_is_on_time(self) -> None:
        assert verdict("10-K", self.deadline, self.deadline, None) is Verdict.ON_TIME

    def test_after_the_deadline_without_a_notice_is_late(self) -> None:
        assert verdict("10-K", date(2023, 3, 2), self.deadline, None) is Verdict.LATE

    def test_a_timely_notice_extends_the_deadline(self) -> None:
        assert notice_in_time(date(2023, 3, 2), self.deadline)
        assert (
            verdict("10-K", date(2023, 3, 16), self.deadline, date(2023, 3, 2))
            is Verdict.WITHIN_EXTENSION
        )

    def test_a_notice_filed_too_late_extends_nothing(self) -> None:
        assert not notice_in_time(date(2023, 3, 3), self.deadline)
        assert verdict("10-K", date(2023, 3, 10), self.deadline, date(2023, 3, 3)) is Verdict.LATE

    def test_past_the_extension_is_late(self) -> None:
        assert verdict("10-K", date(2023, 3, 17), self.deadline, date(2023, 3, 1)) is Verdict.LATE

    def test_a_report_never_filed_is_not_judged_late(self) -> None:
        assert verdict("10-Q", None, self.deadline, date(2023, 3, 1)) is Verdict.NOT_FILED
