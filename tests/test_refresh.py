from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

import duckdb
import pytest

from marketscope.refresh import Outcome, refresh
from marketscope.site_data import export

TABLES: dict[str, tuple[str, ...]] = {
    "dim_bank": ("cik",),
    "fct_bank_quarter": ("cik", "quarter_end"),
}


def build(database: Path, banks: int, tiers: list[str]) -> None:
    connection = duckdb.connect(str(database))
    connection.execute(
        f"create or replace table dim_bank as select range as cik from range({banks})"
    )
    values = ", ".join(
        f"({index}, date '2020-03-31', '{tier}')" for index, tier in enumerate(tiers)
    )
    connection.execute(
        "create or replace table fct_bank_quarter (cik bigint, quarter_end date, metric_tier varchar)"
    )
    connection.execute(f"insert into fct_bank_quarter values {values}")
    connection.close()


@pytest.fixture
def published(tmp_path: Path) -> Path:
    """An export committed by an earlier run: 100 banks, 90 percent of quarters at tier 1."""
    database = tmp_path / "earlier.duckdb"
    build(database, 100, ["1"] * 90 + ["2"] * 10)
    directory = tmp_path / "data" / "site"
    connection = duckdb.connect(str(database), read_only=True)
    export(connection, directory, TABLES, {})
    connection.close()
    return directory


def loaded(database: Path) -> Outcome:
    return Outcome(True, "load", "stubbed")


def succeeds(arguments: Sequence[str], directory: Path) -> int:
    return 0


def snapshot(directory: Path) -> dict[str, bytes]:
    return {path.name: path.read_bytes() for path in directory.glob("*.parquet")}


def test_an_accepted_export_replaces_the_committed_one(published: Path, tmp_path: Path) -> None:
    database = tmp_path / "now.duckdb"
    build(database, 100, ["1"] * 95 + ["2"] * 10)

    outcome, text = refresh(
        database, published, loader=loaded, command=succeeds, tables=TABLES, queries={}
    )

    assert outcome.ok
    assert "| `fct_bank_quarter` | 100 | 105 | +5 |" in text
    rows = duckdb.connect().execute(
        "select count(*) from read_parquet(?)", [str(published / "fct_bank_quarter.parquet")]
    )
    assert rows.fetchone() == (105,)


def test_a_refused_export_leaves_the_committed_one_untouched(
    published: Path, tmp_path: Path
) -> None:
    before = snapshot(published)
    database = tmp_path / "now.duckdb"
    build(database, 90, ["1"] * 90 + ["2"] * 10)

    outcome, text = refresh(
        database, published, loader=loaded, command=succeeds, tables=TABLES, queries={}
    )

    assert not outcome.ok
    assert outcome.stage == "compare"
    assert "dim_bank fell from 100 rows to 90" in outcome.detail
    assert "**Refused:**" in text
    assert snapshot(published) == before


def test_a_failed_build_stops_before_anything_is_exported(published: Path, tmp_path: Path) -> None:
    before = snapshot(published)
    ran: list[str] = []

    def fails_to_build(arguments: Sequence[str], directory: Path) -> int:
        ran.append(arguments[1])
        return 1

    outcome, text = refresh(
        tmp_path / "unused.duckdb",
        published,
        loader=loaded,
        command=fails_to_build,
        tables=TABLES,
        queries={},
    )

    assert (outcome.ok, outcome.stage, text) == (False, "build", "")
    assert ran == ["build"]
    assert snapshot(published) == before


def test_a_failed_load_stops_before_the_build(published: Path, tmp_path: Path) -> None:
    ran: list[str] = []

    def records(arguments: Sequence[str], directory: Path) -> int:
        ran.append(arguments[1])
        return 0

    outcome, _ = refresh(
        tmp_path / "unused.duckdb",
        published,
        loader=lambda database: Outcome(False, "load", "SEC: timeout"),
        command=records,
        tables=TABLES,
        queries={},
    )

    assert (outcome.ok, outcome.detail) == (False, "SEC: timeout")
    assert ran == []


def test_a_local_rebuild_can_skip_the_load_and_the_freshness_check(
    published: Path, tmp_path: Path
) -> None:
    database = tmp_path / "now.duckdb"
    build(database, 100, ["1"] * 95 + ["2"] * 10)
    ran: list[str] = []

    def records(arguments: Sequence[str], directory: Path) -> int:
        ran.append(arguments[1])
        return 0

    def must_not_load(database: Path) -> Outcome:
        raise AssertionError("the load was skipped")

    outcome, _ = refresh(
        database,
        published,
        loader=must_not_load,
        command=records,
        tables=TABLES,
        queries={},
        skip_load=True,
        skip_freshness=True,
    )

    assert outcome.ok
    assert ran == ["build"]
