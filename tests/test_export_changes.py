from __future__ import annotations

from pathlib import Path

import duckdb
import pytest

from marketscope.export_changes import compare, summary, table_counts, tier_shares


def write(directory: Path, table: str, select: str) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    duckdb.connect().sql(select).write_parquet(str(directory / f"{table}.parquet"))


def panel(directory: Path, tiers: list[str | None]) -> None:
    values = ", ".join("null" if tier is None else f"'{tier}'" for tier in tiers)
    write(directory, "fct_bank_quarter", f"select unnest([{values}]::varchar[]) as metric_tier")


def bank(directory: Path, rows: int) -> None:
    write(directory, "dim_bank", f"select range as cik from range({rows})")


@pytest.fixture
def before(tmp_path: Path) -> Path:
    directory = tmp_path / "before"
    panel(directory, ["1"] * 90 + ["2"] * 8 + [None] * 2)
    bank(directory, 100)
    return directory


def test_counts_and_shares_are_read_from_the_files(before: Path) -> None:
    assert table_counts(before) == {"dim_bank": 100, "fct_bank_quarter": 100}
    assert tier_shares(before) == pytest.approx({"1": 0.9, "2": 0.08, "none": 0.02})


def test_a_new_quarter_of_rows_is_accepted(before: Path, tmp_path: Path) -> None:
    after = tmp_path / "after"
    panel(after, ["1"] * 95 + ["2"] * 8 + [None] * 2)
    bank(after, 100)

    comparison = compare(before, after)

    assert comparison.accepted
    assert "| `fct_bank_quarter` | 100 | 105 | +5 |" in summary(comparison)


def test_a_table_that_loses_rows_is_refused(before: Path, tmp_path: Path) -> None:
    after = tmp_path / "after"
    panel(after, ["1"] * 90 + ["2"] * 8 + [None] * 2)
    bank(after, 97)

    comparison = compare(before, after)

    assert comparison.refusals == ["dim_bank fell from 100 rows to 97, more than 2% of them"]
    assert "**Refused:**" in summary(comparison)


def test_a_small_loss_is_allowed(before: Path, tmp_path: Path) -> None:
    after = tmp_path / "after"
    panel(after, ["1"] * 90 + ["2"] * 8 + [None] * 2)
    bank(after, 98)

    assert compare(before, after).accepted


def test_a_missing_table_is_refused(before: Path, tmp_path: Path) -> None:
    after = tmp_path / "after"
    panel(after, ["1"] * 90 + ["2"] * 8 + [None] * 2)

    assert compare(before, after).refusals == ["dim_bank was exported before and is missing now"]


def test_a_fall_in_tier_1_coverage_is_refused(before: Path, tmp_path: Path) -> None:
    after = tmp_path / "after"
    panel(after, ["1"] * 85 + ["2"] * 13 + [None] * 2)
    bank(after, 100)

    assert compare(before, after).refusals == [
        "the tier 1 share of bank-quarters fell from 90.0% to 85.0%"
    ]


def test_an_export_without_the_panel_cannot_be_compared(tmp_path: Path) -> None:
    bank(tmp_path / "empty", 3)

    with pytest.raises(FileNotFoundError, match="fct_bank_quarter"):
        tier_shares(tmp_path / "empty")
